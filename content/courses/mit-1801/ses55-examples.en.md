# Worked Example: Probability Functions

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

A **Poisson process** is a situation in which some phenomenon occurs at a constant average rate. Each occurrence is independent of all the others; in a Poisson process, an event does not become more likely just because a long time has passed since the last occurrence. The locations of potholes on a highway, or a radioactive substance emitting particles over time, might both be Poisson processes.

The probability density function

$$
f(x) = \begin{cases} \lambda e^{-\lambda x}, & x \ge 0, \\ 0, & x < 0 \end{cases}
$$

describes the relative likelihood that an event occurs at time or position $x$, where $\lambda$ gives the average rate of occurrence.

The probability that an event occurs in the interval between $a$ and $b$ — namely, $P(a < x < b)$ — is given by

$$
\int_a^b f(x)\,dx
$$

Compute this integral:

a) the case where $a$ and $b$ are both positive (assume $a < b$);

b) the case where $a \le 0$ and $b > 0$;

c) the case where $a \le 0$ and $b \le 0$.

<details>
<summary>Solution</summary>

The three parts get progressively easier; you may want to start with the last one and work backwards.

**a)** Since on the whole interval from $a$ to $b$ we have $x > 0$,

$$
\int_a^b f(x)\,dx = \int_a^b \lambda e^{-\lambda x}\,dx.
$$

An antiderivative of $\lambda e^{-\lambda x}$ is $-e^{-\lambda x}$; from here the computation is straightforward:

$$
\int_a^b \lambda e^{-\lambda x}\,dx = -e^{-\lambda x}\Big|_a^b = -e^{-\lambda b} - (-e^{-\lambda a}) = e^{-\lambda a} - e^{-\lambda b}.
$$

Given a Poisson distribution with rate parameter $\lambda$, when $b \ge a > 0$, the probability that an event occurs in the interval $[a, b]$ is $e^{-\lambda a} - e^{-\lambda b}$.

**b)** We have not yet done many examples of integrating piecewise-defined functions, but we can use the geometric interpretation of the definite integral to decide what to do.

On the interval $[a, 0]$, $f(x) = 0$, so the area under this part of the graph is 0. On the interval $[0, b]$, $f(x) = \lambda e^{-\lambda x}$. The area under the graph of $f(x)$ between $a$ and $b$ must therefore be

$$
\int_a^b f(x)\,dx = \int_a^0 f(x)\,dx + \int_0^b f(x)\,dx = 0 + \int_0^b \lambda e^{-\lambda x}\,dx = -e^{-\lambda x}\Big|_0^b = 1 - e^{-\lambda b}.
$$

**c)** This computation is trivial. On the interval $[a, b]$, $f(x) = 0$. The area between the graph of $f$ and the $x$-axis is 0, so when $a, b \le 0$,

$$
\int_a^b f(x)\,dx = 0.
$$

</details>
