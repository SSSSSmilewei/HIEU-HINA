# Worked Example: Exponential Growth and Inhibited Growth

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

a) The differential equation $\dfrac{dy}{dx} = ry$ describes a situation in which a population size $y$ increases at a rate proportional to its size. Use separation of variables to find a solution to this equation.

b) The differential equation $\dfrac{dy}{dx} = ry(s - y)$ (with $s > 0$) describes change in a population which tends toward a fixed size $s$. For example, this might describe a population in which food or space is limited. Use separation of variables and the fact

$$
\int \frac{dy}{y(s - y)} = \frac1s\ln\left|\frac{y}{s - y}\right| + c
$$

to find a solution to this equation.

<details>
<summary>Solution</summary>

**a)** The solution to this problem is similar to the example presented in lecture. We separate the variables, integrate both sides, and then simplify the logarithmic equation that results:

$$
\begin{aligned}
\frac{dy}{dx} &= ry \\
\frac{dy}{y} &= r\,dx \\
\int \frac{dy}{y} &= \int r\,dx \\
\ln|y| &= rx + c \\
|y| &= e^{rx + c} = e^ce^{rx} \\
y &= ae^{rx}.
\end{aligned}
$$

Note that when $x = 0$, $y = a$. If the variable $x$ represents time, the equation $y = ae^{rx}$ gives the size of a population at time $x$ if the initial population was $a$ and the rate of change of the population is $r$ times the current size of the population.

**b)** Before we start solving the problem, let's think about what the equation $\dfrac{dy}{dx} = ry(s - y)$ says about the rate of change in population. Notice that $y(s - y)$ is positive for $0 < y < s$ and negative otherwise. If the size $y$ of the population is greater than $s$, the rate of change $\dfrac{dy}{dx}$ is negative and the population shrinks until $y \le s$.

This differential equation can also be solved by separation of variables, but the antidifferentiation involved is more difficult:

$$
\begin{aligned}
\frac{dy}{y(s - y)} &= r\,dx && (\text{separate variables}) \\
\int \frac{dy}{y(s - y)} &= \int r\,dx && (\text{integrate both sides}) \\
\frac1s\ln\left|\frac{y}{s - y}\right| &= rx + c && (\text{using the hint}) \\
\ln\left|\frac{y}{s - y}\right| &= s(rx + c) && (\text{simplify}) \\
\left|\frac{y}{s - y}\right| &= e^{srx + sc} \\
\frac{y}{s - y} &= ae^{srx} \\
y &= ae^{srx}(s - y) \\
y + yae^{srx} &= sae^{srx} \\
y &= \frac{sae^{srx}}{1 + ae^{srx}}.
\end{aligned}
$$

Note that as the value of $x$ approaches infinity, the value of $y$ approaches $s$. Our original analysis of the differential equation suggested that the value of $y$ would increase when it was below $s$ and decrease when it was above $s$, so it is not surprising to find that the value of $y$ tends toward the value of $s$.

(This curve is called a **logistic curve** and is common in ecology and epidemiology.)

</details>
