# Worked Example: ∫tan³x dx

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use the methods you have learned to integrate the function $\tan^3(x)$.

<details>
<summary>Solution</summary>

This is a relatively simple integral; the method below uses one substitution, together with the identity $\sec^2x = 1 + \tan^2x$ and the result $\displaystyle\int \tan x\,dx = -\ln|\cos x| + c$.

$$
\begin{aligned}
\int \tan^3x\,dx &= \int \tan x\tan^2x\,dx && (\text{reduce the power with an identity}) \\
&= \int \tan x(\sec^2x - 1)\,dx \\
&= \int \underbrace{\tan x}_{u}\,\underbrace{\sec^2x\,dx}_{du} - \int \tan x\,dx \\
&= \int u\,du - (-\ln|\cos x| + c) \\
&= \frac12u^2 + \ln|\cos x| + c \\
&= \frac12\tan^2x + \ln|\cos x| + c.
\end{aligned}
$$

</details>
