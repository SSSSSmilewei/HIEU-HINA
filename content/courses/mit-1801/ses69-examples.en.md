# Worked Example: ∫sin⁴x cos²x dx

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Compute $\displaystyle\int \sin^4(x)\cos^2(x)\,dx$.

<details>
<summary>Solution</summary>

Because all the exponents in this problem are even, our chosen method of solution will use the half-angle formulas:

$$
\cos^2\theta = \frac{1 + \cos(2\theta)}{2}, \qquad \sin^2\theta = \frac{1 - \cos(2\theta)}{2}.
$$

Because there is a lot of writing to do before we actually integrate, we first do some “scratch work”, reducing the integrand to a form we know how to integrate:

$$
\begin{aligned}
\sin^4x\cos^2x &= (\sin^2x)^2\cos^2x \\
&= \left(\frac{1 - \cos(2x)}{2}\right)^2\left(\frac{1 + \cos(2x)}{2}\right) \\
&= \left(\frac{1 - 2\cos(2x) + \cos^2(2x)}{4}\right)\left(\frac{1 + \cos(2x)}{2}\right) \\
&= \frac{1 - 2\cos(2x) + \cos^2(2x) + \cos(2x) - 2\cos^2(2x) + \cos^3(2x)}{8} \\
&= \frac{1 - \cos(2x) - \cos^2(2x) + \cos^3(2x)}{8}.
\end{aligned}
$$

That is as far as the scratch work needs to go, because we know

$$
\int \cos^2(2x)\,dx = \frac x2 + \frac{\sin(4x)}{8} + c_1, \qquad \int \cos^3(2x)\,dx = \frac12\sin(2x) - \frac16\sin^3(2x) + c_2.
$$

(The first formula is obtained from the result of Clip 1 with the substitution $u = 2x$; the second is the worked example from Session 68.)

Thus

$$
\begin{aligned}
\int \sin^4x\cos^2x\,dx &= \int \frac{1 - \cos(2x) - \cos^2(2x) + \cos^3(2x)}{8}\,dx \\
&= \frac18\left[x - \frac12\sin(2x) - \left(\frac x2 + \frac{\sin(4x)}{8} + c_1\right) + \left(\frac12\sin(2x) - \frac16\sin^3(2x) + c_2\right)\right] \\
&= \frac18\left[\frac x2 - \frac{\sin(4x)}{8} - \frac16\sin^3(2x)\right] + C \\
&= \frac{x}{16} - \frac{\sin(4x)}{64} - \frac{\sin^3(2x)}{48} + C.
\end{aligned}
$$

It is hard to check whether this answer is correct. If $C = 0$, it is an odd function, which at least is consistent with the integrand being even. (You can also spot-check several values of $x$ on a calculator using numerical differentiation.)

(*Translator's note: the original writes $\displaystyle\int \cos^2(2x)\,dx$ as $\dfrac x2 + \dfrac{\sin(2x)}{4} + c_1$; it should be $\dfrac x2 + \dfrac{\sin(4x)}{8} + c_1$, and consequently the original's final answer $\dfrac{x}{16} - \dfrac{\sin(2x)}{32} - \dfrac{\sin^3(2x)}{48} + C$ is also wrong: differentiating it does not give back the integrand. The translation has been corrected accordingly; the corrected answer was verified by numerical differentiation.*)

</details>
