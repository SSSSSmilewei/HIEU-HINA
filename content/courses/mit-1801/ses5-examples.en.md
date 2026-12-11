# Worked Example: Limits and Discontinuities

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Which of the following require the use of one-sided limits? For each part, find the one-sided or two-sided limit.

1. $\displaystyle\lim_{x \to 0} \sqrt{x}$
2. $\displaystyle\lim_{x \to -1} \frac{1}{x + 1}$
3. $\displaystyle\lim_{x \to 1} \frac{1}{(x - 1)^4}$
4. $\displaystyle\lim_{x \to 0} |\sin x|$
5. $\displaystyle\lim_{x \to 0} \frac{|x|}{x}$

<details>
<summary>Solution</summary>

1. The function $f(x) = \sqrt{x}$ is defined only for nonnegative $x$, so here we must use a one-sided limit from the right. A calculator or a graph quickly shows that $\displaystyle\lim_{x \to 0^+} \sqrt{x} = 0$.

2. As $x$ approaches $-1$, the denominator tends to 0, and the magnitude of $\dfrac{1}{x + 1}$ grows without bound. For $x < -1$ the expression takes on large negative values, while for $x > -1$ it takes on large positive values, so the left-hand and right-hand limits are different and only the one-sided limits exist:
   $$
   \lim_{x \to -1^-} \frac{1}{x + 1} = -\infty, \qquad \lim_{x \to -1^+} \frac{1}{x + 1} = \infty.
   $$

3. The magnitude of this expression likewise grows without bound, but it is always positive. We may say that $\displaystyle\lim_{x \to 1} \frac{1}{(x - 1)^4} = \infty$.

4. Here
   $$
   \lim_{x \to 0^+} |\sin x| = \lim_{x \to 0^-} |\sin x| = 0,
   $$
   so there is no need to use one-sided limits.

5. One-sided limits must be used, because
   $$
   \lim_{x \to 0^+} \frac{|x|}{x} = 1, \qquad \lim_{x \to 0^-} \frac{|x|}{x} = -1.
   $$

</details>
