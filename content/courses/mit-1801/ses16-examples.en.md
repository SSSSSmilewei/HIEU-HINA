# Worked Example: Compound Interest

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

If you invest $P$ dollars at the annual interest rate $r$, then after one year the interest is $I = rP$ dollars, and the total amount is $A = P + I = P(1 + r)$. This is **simple interest**.

For **compound interest**, the year is divided into $k$ equal time periods and the interest is calculated and added to the account at the end of each period. So at the end of the first period, $A = P\left(1 + r\left(\frac1k\right)\right)$; this is the new amount for the second period, at the end of which $A = P\left(1 + \frac rk\right)\left(1 + \frac rk\right)$. Continuing this way, at the end of the year the amount is

$$
A = P\left(1 + \frac rk\right)^k.
$$

The compound interest rate $r$ thus earns the same in a year as the simple interest rate

$$
\left(1 + \frac rk\right)^k - 1
$$

does; this equivalent simple interest rate is in bank jargon the "annual percentage rate", or APR.¹

1. Compute the APR of 5% compounded monthly and daily.²
2. As in problem 1, compute the APR of 10% compounded monthly, biweekly ($k = 26$), and daily. (We have thrown in the biweekly rate because loans can be paid off biweekly.)

¹ Banks are required to reveal this so-called APR when they offer loans. The APR also takes into account certain bank fees known as "points". Unfortunately, not all fees are included in it, and the true costs are higher if the loan is paid off early.

² For daily compounding assume that the year has 365 days, not 365.25 days. Banks are quite careful about these subtle differences. If you look at official tables of rates from pre-calculator days you will find that they are off by small amounts, because U.S. regulations permitted banks to pretend that a year has 360 days.

<details>
<summary>Solution</summary>

**1.** You've been given the formula:

$$
\text{APR} = \left(1 + \frac rk\right)^k - 1.
$$

All that remains is to determine values for $r$ and $k$, then evaluate the expression.

In problem 1 the interest rate $r$ is 5%, hence $r = 0.05$. (If you accidentally let $r = 5$, you solved the problem for a 500% interest rate.) Months divide the year into 12 equal time periods, so to calculate the APR of 5% interest compounded monthly you use $k = 12$. In order to obtain a numerical estimate of the APR you will want to use a calculator:

$$
\text{APR of a 5\% rate compounded monthly} = \left(1 + \frac{0.05}{12}\right)^{12} - 1 \approx 1.0512 - 1 \approx 5.12\%.
$$

To calculate the APR of 5% interest compounded daily, we evaluate the expression at the values $r = 0.05$ (the interest rate remains the same) and $k = 365$:

$$
\text{APR of a 5\% rate compounded daily} = \left(1 + \frac{0.05}{365}\right)^{365} - 1 \approx 1.0513 - 1 \approx 5.13\%.
$$

We chose to write our final answer with three significant figures for two reasons. First, we need at least three digits to detect a difference between compounding monthly and compounding daily. Second, our estimate of the number of days in a year has three significant figures.

**2.** In problem 2, $r = 0.1$ through the whole solution and $k$ takes on the values of 12, 26 and 365:

$$
\begin{aligned}
\text{compounded monthly:}\quad &\left(1 + \frac{0.1}{12}\right)^{12} - 1 \approx 0.10471 \approx 10.47\% \\
\text{compounded biweekly:}\quad &\left(1 + \frac{0.1}{26}\right)^{26} - 1 \approx 0.10496 \approx 10.50\% \\
\text{compounded daily:}\quad &\left(1 + \frac{0.1}{365}\right)^{365} - 1 \approx 0.105156 \approx 10.52\%
\end{aligned}
$$

Notice that once again the difference in the APR of the different methods of compounding is only a few hundredths of a percent. The difference between compound interest and simple interest is more significant.

</details>
