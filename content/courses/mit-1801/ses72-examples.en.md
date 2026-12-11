# Worked Example: Substitution Practice

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use a trigonometric substitution to integrate the function $f(x) = x\sqrt{x^2 - 9}$. Then check your answer by integrating with the substitution $u = x^2$.

<details>
<summary>Solution</summary>

Consulting the summary of trigonometric substitutions, we see that when an expression contains a factor of $\sqrt{x^2 - 3^2}$, the recommended method is the substitution $x = 3\sec\theta$, for which $dx = 3\sec\theta\tan\theta\,d\theta$, and

$$
\sqrt{x^2 - 9} = \sqrt{(3\sec\theta)^2 - 9} = \sqrt{9\sec^2\theta - 9} = 3\sqrt{\sec^2\theta - 1} = 3\tan\theta.
$$

Make this substitution and simplify:

$$
\int x\sqrt{x^2 - 9}\,dx = \int (3\sec\theta)(3\tan\theta)\,3\sec\theta\tan\theta\,d\theta = 27\int \sec^2\theta\tan^2\theta\,d\theta.
$$

Now substitute $u = \tan\theta$, so $du = \sec^2\theta\,d\theta$:

$$
\int x\sqrt{x^2 - 9}\,dx = 27\int \sec^2\theta\tan^2\theta\,d\theta = 27\int u^2\,du = 27\frac{u^3}{3} + c = 9\tan^3\theta + c.
$$

We have an answer in terms of $\tan\theta$, but we want one in terms of $x$. We know that $x = 3\sec\theta$, i.e. $\sec\theta = \frac x3$. With this in mind (or with $\cos\theta = \frac3x$), draw a right triangle with one angle equal to $\theta$, where the side adjacent to $\theta$ has length 3 and the hypotenuse has length $x$. By the Pythagorean theorem, the side opposite $\theta$ has length $\sqrt{x^2 - 9}$, and

$$
\tan\theta = \frac{\sqrt{x^2 - 9}}{3}.
$$

Now we can complete the computation:

$$
\int x\sqrt{x^2 - 9}\,dx = 9\tan^3\theta + c = 9\left(\frac{\sqrt{x^2 - 9}}{3}\right)^3 + c = \frac13(x^2 - 9)^{3/2} + c.
$$

The computation above is correct, but the integral can be computed more quickly and reliably with the substitution $u = x^2 - 9$. With this approach, $du = 2x\,dx$, i.e. $x\,dx = \frac12du$:

$$
\int x\sqrt{x^2 - 9}\,dx = \int \sqrt u\,\frac12\,du = \frac12 \cdot \frac23u^{3/2} + c = \frac13u^{3/2} + c = \frac13(x^2 - 9)^{3/2} + c.
$$

</details>
