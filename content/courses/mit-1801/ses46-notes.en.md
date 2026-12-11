# Riemann Sums

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Riemann Sums

We haven't yet finished with approximating the area under a curve using sums of areas of rectangles, but we won't use any more elaborate geometric arguments to compute those sums.

> Figure 1: Area under a curve: the area under the curve $y = f(x)$ from $a$ to $b$, with a point $c_i$ chosen in the $i$th subinterval.

The general procedure for computing the definite integral $\displaystyle\int_a^b f(x)\,dx$ is:

- Divide $[a, b]$ into $n$ equal pieces of length $\Delta x = \dfrac{b - a}{n}$.
- Pick any value $c_i$ in the $i$th interval and use $f(c_i)$ as the height of the rectangle.
- Sum the areas of the rectangles:

$$
f(c_1)\Delta x + f(c_2)\Delta x + \cdots + f(c_n)\Delta x = \sum_{i=1}^n f(c_i)\Delta x.
$$

The sum $\displaystyle\sum_{i=1}^n f(c_i)\Delta x$ is called a **Riemann sum**.

This notation is supposed to be reminiscent of Leibniz' notation. In the limit as $n$ goes to infinity, this sum approaches the value of the definite integral:

$$
\lim_{n \to \infty} \sum_{i=1}^n f(c_i)\Delta x = \int_a^b f(x)\,dx,
$$

That is, the area under the curve $y = f(x)$ above $[a, b]$.

## Clip 2: Example: Cumulative Debts

In this example we see an integral that represents a cumulative sum, rather than an area.

Let $t$ be time in years, and $f(t)$ be measured in dollars/year; $f(t)$ is a borrowing rate.

Notice the units in this problem; they are one of the reasons we include a differential like $dx$ in all of our integrals. This notation is consistent with units, helps in changing variables, and allows us to develop meaningful formulas which are consistent across the board.

Suppose you're borrowing money every day; then $\Delta t = \dfrac{1}{365}$ years. In terms of years, this is a nearly infinitesimal interval of time. Your borrowing rate varies over the year; you borrow more when you need more, and less when you need less. How much do you borrow?

On Day 45, which is at $t = 45/365$, you borrowed $f\left(\dfrac{45}{365}\right)\Delta t = f\left(\dfrac{45}{365}\right)\dfrac{1}{365}$. Here $f(t)$ is measured in dollars per year and $\Delta t$ is measured in years, so $f\left(\frac{45}{365}\right)\frac{1}{365}$ is a number of dollars; in fact it's the amount that you actually borrow on the 45th day.

The total amount borrowed in an entire year is:

$$
\sum_{i=1}^{365} f\left(\frac{i}{365}\right)\Delta t.
$$

This is a messy sum, but your bank knows how to keep track of it. However, when we're modeling trading strategies and trying to cleverly optimize how much you borrow, how much you spend, and how much you invest, you will want to replace it by $\displaystyle\int_0^1 f(t)\,dt$. If $\Delta t = \frac{1}{365}$, this is probably a good enough approximation.

But we're not done yet; it's equally important to model how much you **owe**, in addition to how much you borrowed. Since we assumed that we could approximate the Riemann sum by an integral, we'll also assume that the interest on our debt is compounded continuously. If we start with a debt of $P$, then after time $t$ you owe $Pe^{rt}$, where $r$ is the interest rate. Let's assume you're borrowing at a 5% interest rate; then $r = 0.05$ per year.

Over the course of the year you borrowed the amounts $f\left(\frac{i}{365}\right)\Delta t$. When you borrow this amount, the amount of time left in the year is $T = 1 - \dfrac{i}{365}$, which is the amount of time this incremental debt will accumulate interest. So a debt of $f\left(\frac{i}{365}\right)\Delta t$ on day $i$ increases to a debt of

$$
f\left(\frac{i}{365}\right)\Delta t\,e^{r\left(1 - \frac{i}{365}\right)}.
$$

Sum these terms to get your total debt at the end of the year:

$$
\sum_{i=1}^{365} f\left(\frac{i}{365}\right)\Delta t\,e^{r\left(1 - \frac{i}{365}\right)} \longrightarrow \int_0^1 e^{r(1 - t)}f(t)\,dt.
$$

If you're trying to decide a borrowing strategy, you're faced with integrals of this type.

## Clip 3: Example: Cumulative Debt (continued)

The notes accompanying this clip are the same as those for Clip 2; see above.
