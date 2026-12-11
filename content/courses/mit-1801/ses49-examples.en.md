# Worked Example: Integration by Change of Variables

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use a change of variables to compute the following integrals. Change both the variable and the limits of substitution.

a) $\displaystyle\int_0^4 \sqrt{3x + 4}\,dx$    b) $\displaystyle\int_1^3 \frac{x}{x^2 + 1}\,dx$    c) $\displaystyle\int_0^{\pi/2} \sin^5 x\cos x\,dx$

<details>
<summary>Solution</summary>

**a)** The integrand of $\displaystyle\int_0^4 \sqrt{3x + 4}\,dx$ consists of a (relatively complicated) square root function with a simple expression inside it. Expressions used as input to complicated functions are good candidates for substitution; if we let $u = 3x + 4$ then $du = 3\,dx$ and $dx = \frac13du$. When $x = 0$, $u = 4$; when $x = 4$, $u = 16$.

We now know enough to rewrite the integrand and limits of integration in terms of $u$, after which we can complete the integral:

$$
\int_{x=0}^{x=4} \sqrt{3x + 4}\,dx = \int_{u=4}^{u=16} \sqrt u\,\frac13du = \frac13\left[\frac23u^{3/2}\right]_4^{16} = \frac29\left(16^{3/2} - 4^{3/2}\right) = \frac29(64 - 8) = \frac{112}{9} \approx 12.
$$

We can see from a rough graph of the function that the value of the integral must be between 8 and 16, so this is a reasonable answer.

**b)** In this example, the most complicated operation is division by $x^2 + 1$. We'll try the substitution $u = x^2 + 1$:

$$
u = x^2 + 1, \qquad du = 2x\,dx, \qquad x\,dx = \frac12du.
$$

When $x = 1$, $u = 2$; when $x = 3$, $u = 10$.

$$
\int_1^3 \frac{x}{x^2 + 1}\,dx = \int_{u=2}^{u=10} \frac1u \cdot \frac12du = \frac12\ln u\Big|_2^{10} = \frac12(\ln 10 - \ln 2) = \frac12\ln\left(\frac{10}{2}\right) = \ln\sqrt5 \approx 0.80.
$$

This answer is not easy to check, but by using an electronic graphing tool we can confirm that it is approximately correct.

**c)** Although the sine and cosine functions may be the most complicated part of this problem, performing the substitution $u = x$ does not help us integrate this expression. We shift our focus to the next most complicated operation — exponentiation.

Let $u = \sin x$. Then $du = \cos x\,dx$; when $x = 0$, $u = 0$, and when $x = \pi/2$, $u = 1$.

$$
\int_0^{\pi/2} \sin^5 x\cos x\,dx = \int_{x=0}^{x=\pi/2} (\sin x)^5 \cdot \cos x\,dx = \int_0^1 u^5\,du = \frac16u^6\Big|_0^1 = \frac16 \cdot 1^6 - \frac16 \cdot 0^6 = \frac16.
$$

Again the answer is hard to check without graphing. It seems reasonable given the fact that $0 \le \sin x \le 1$ on the interval in question.

</details>
