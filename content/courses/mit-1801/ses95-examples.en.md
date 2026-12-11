# Worked Example: Using the Ratio Test

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The **ratio test** is another method for determining whether the sum $\displaystyle\sum_{n=n_0}^\infty a_n$ (with $n$ for all $a_n > 0$) converges or diverges. To apply the ratio test, find the ratio $\dfrac{a_{n+1}}{a_n}$ and let

$$
L = \lim_{n \to \infty} \frac{a_{n+1}}{a_n}.
$$

This test has three possible outcomes:

- $L < 1$ ⟙ the series converges.
- $L > 1$ ⟙ the series diverges.
- $L = 1$ No conclusion; the series may converge or diverge.

Apply the ratio test to each of the following series. Note that not all of them satisfy the hypotheses required by this version of the ratio test.

a) $\displaystyle\sum_{n=1}^\infty \frac{1}{\sqrt[3]{n}}$

b) $\displaystyle\sum_{n=0}^\infty \frac{(n!)^2}{(2n)!}$

c) $\displaystyle\sum_{n=0}^\infty \frac{(-3)^n}{n!}$

(The original starts part (a) at $n = 0$, but the $n = 0$ term is undefined, so the translation starts at $n = 1$; the conclusion is unaffected.)

<details>
<summary>Solution</summary>

**a)** This series satisfies the hypotheses of the ratio test; here $a_n = \dfrac{1}{\sqrt[3]{n}} > 0$.

To apply the test, first compute the ratio of consecutive terms:

$$
\frac{a_{n+1}}{a_n} = \frac{1/\sqrt[3]{n + 1}}{1/\sqrt[3]{n}} = \frac{\sqrt[3]{n}}{\sqrt[3]{n + 1}} = \sqrt[3]{\frac{n}{n + 1}}.
$$

Next, find the limit of this ratio as $n$ tends to infinity. When we have difficulty determining the limit of a ratio of polynomials, we use polynomial long division to expand this “improper fraction”:

$$
L = \lim_{n \to \infty} \sqrt[3]{\frac{n}{n + 1}} = \lim_{n \to \infty} \sqrt[3]{1 - \frac{1}{n + 1}} = \sqrt[3]{1} = 1.
$$

The ratio test is inconclusive; we still do not know whether the series converges or diverges. A different test, such as the integral test, may be more effective.

(Added by this site: by integral comparison, $\displaystyle\int_1^\infty \frac{dx}{x^{1/3}}$ diverges ($\frac13 \le 1$), so the series diverges.)

**b)** This part offers some practice with factorials. We have seen that repeatedly differentiating a polynomial produces products of consecutive integers resembling factorials; that is one of many reasons factorials show up in computations with series. To begin, we rewrite each factorial as a product:

$$
n! = 1 \cdot 2 \cdot 3 \cdots (n - 1) \cdot n.
$$

After some practice, you will no longer need this expansion.

This series satisfies the hypotheses of the ratio test, $a_n = \dfrac{(n!)^2}{(2n)!} > 0$. The ratio of consecutive terms is

$$
\frac{a_{n+1}}{a_n} = \frac{((n + 1)!)^2/(2(n + 1))!}{(n!)^2/(2n)!} = \frac{((n + 1)!)^2}{(2(n + 1))!} \cdot \frac{(2n)!}{(n!)^2}.
$$

We might want to cancel the 2's, but the order of operations does not allow it — the factorials must be expanded first. Note that

$$
(n + 1)! = 1 \cdot 2 \cdot 3 \cdots n \cdot (n + 1) = n! \cdot (n + 1).
$$

$$
\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{(n!(n + 1))^2}{1 \cdot 2 \cdots 2n \cdot (2n + 1) \cdot (2n + 2)} \cdot \frac{1 \cdot 2 \cdots (2n - 1) \cdot 2n}{(n!)^2} \\
&= \frac{(n!)^2 \cdot (n + 1)^2}{(2n + 1) \cdot (2n + 2)} \cdot \frac{1}{(n!)^2} = \frac{(n + 1)^2}{(2n + 1) \cdot (2n + 2)} = \frac{n + 1}{2(2n + 1)}.
\end{aligned}
$$

Now take the limit to get the result of the test:

$$
L = \lim_{n \to \infty} \frac{a_{n+1}}{a_n} = \lim_{n \to \infty} \frac{n + 1}{2(2n + 1)} = \lim_{n \to \infty} \left(\frac14 + \frac{1}{4(2n + 1)}\right) = \frac14.
$$

Since $L < 1$, we know that the series definitely converges. This tells us that for large $n$, the value of each term, $\dfrac{1 \cdot 2 \cdots n}{(n + 1)(n + 2) \cdots 2n}$, is very small.

(*Translator's note: the original writes here “since $L < 0$”; it should be $L < 1$, and the translation has been corrected.*)

**c)** This series does **not** satisfy the hypotheses of the ratio test; its terms are not all positive.

Indeed, $\left|\displaystyle\sum_{n=0}^\infty \frac{(-3)^n}{n!}\right| \le \displaystyle\sum_{n=0}^\infty \left|\frac{(-3)^n}{n!}\right|$. (How would you prove it?) We apply the ratio test to the second series to determine whether the first series converges.

So $a_n = \left|\dfrac{(-3)^n}{n!}\right| > 0$, and the ratio test applies:

$$
\frac{a_{n+1}}{a_n} = \frac{|(-3)^{n+1}/(n + 1)!|}{|(-3)^n/n!|} = \left|\frac{(-3)^{n+1} \cdot n!}{(n + 1)! \cdot (-3)^n}\right| = \left|\frac{-3}{n + 1}\right| = \frac{3}{n + 1},
$$

$$
L = \lim_{n \to \infty} \frac{a_{n+1}}{a_n} = \lim_{n \to \infty} \frac{3}{n + 1} = 0.
$$

By the ratio test, the sum of the absolute values of the terms converges, so the series itself must converge (an absolutely convergent series always converges). This tells us that $n!$ grows much faster than $3^n$.

</details>
