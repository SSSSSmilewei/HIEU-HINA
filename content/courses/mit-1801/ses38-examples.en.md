# Worked Example: Antiderivative of tan x sec²x

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Compute $\displaystyle\int \tan x\sec^2 x\,dx$ in two different ways:

a) By substituting $u = \tan x$.

b) By substituting $v = \sec x$.

c) Compare the two results.

<details>
<summary>Solution</summary>

**a)** If $u = \tan x$, then $du = \sec^2 x\,dx$, and:

$$
\int \tan x\sec^2 x\,dx = \int u\,du = \frac12u^2 + c = \frac12\tan^2 x + c.
$$

**b)** If $v = \sec x$, then $dv = \sec x\tan x\,dx$, and:

$$
\int \tan x\sec^2 x\,dx = \int \sec x(\tan x\sec x\,dx) = \int v\,dv = \frac12v^2 + C = \frac12\sec^2 x + C.
$$

**c)** At first glance you may think you made a mistake; it is not true that $\tan^2 x = \sec^2 x$. However, you can see from the graph in Figure 1 that your two answers may only differ by a constant.

> Figure 1: The graphs of $\tan^2 x$ (blue) and $\sec^2 x$ (red): same shape, offset vertically by 1.

In fact, that is the case:

$$
\tan^2 x = \frac{\sin^2 x}{\cos^2 x} = \frac{1 - \cos^2 x}{\cos^2 x} = \sec^2 x - 1.
$$

We conclude that $\frac12\tan^2 x = \frac12\sec^2 x - \frac12$, so the two results are equivalent up to an added constant. Both answers are correct.

</details>
