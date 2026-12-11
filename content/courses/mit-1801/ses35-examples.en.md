# Worked Example: |sin b − sin a| vs. |b − a|

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use what we've learned about the mean value theorem to compare the values of $|\sin b - \sin a|$ and $|b - a|$.

<details>
<summary>Solution</summary>

We could solve this problem by starting with the mean value theorem, but we save some time if we recall from lecture that

$$
\min_{a \le x \le b} f'(x) \le \frac{f(b) - f(a)}{b - a} = f'(c) \le \max_{a \le x \le b} f'(x),
$$

If $f(x) = \sin x$, then $f'(x) = \cos x$, and this inequality becomes

$$
\min_{a \le x \le b} \cos x \le \frac{\sin b - \sin a}{b - a} \le \max_{a \le x \le b} \cos x.
$$

We do not know the values of $a$ and $b$, but we know that the cosine function ranges from $-1$ to 1. Replacing our unknown upper and lower bounds by these known bounds, we get:

$$
-1 \le \frac{\sin b - \sin a}{b - a} \le 1,
$$

or (assuming $b > a$):

$$
-(b - a) \le \sin b - \sin a \le b - a.
$$

We conclude that $|\sin b - \sin a| \le |b - a|$. This is a surprisingly useful result derived solely from the fact that the slope of the sine curve is never greater than 1 or less than $-1$.

</details>
