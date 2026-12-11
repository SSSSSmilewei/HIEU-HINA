# Worked Example: lim sin x/(1 − cos x)

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

In this problem, try to use approximations to find

$$
\lim_{x \to 0} \frac{\sin x}{1 - \cos x}.
$$

a) Substitute the linear approximations of $\sin x$ and $\cos x$ into this expression. Can you see what the limit is?

b) Substitute the quadratic approximations of $\sin x$ and $\cos x$ into this expression. Can you see what the limit is?

<details>
<summary>Solution</summary>

If in the quotient $\dfrac{\sin x}{1 - \cos x}$ we replace $x$ by 0, the result is the form $\dfrac00$. This interesting limit can be investigated using approximations; the result is similar to what one gets with L'Hôpital's rule.

**a)** Recall that the linear approximations of $\sin x$ and $\cos x$ near $x = 0$ are

$$
\cos x \approx 1, \qquad \sin x \approx x.
$$

Thus

$$
\lim_{x \to 0} \frac{\sin x}{1 - \cos x} \approx \lim_{x \to 0} \frac{x}{1 - 1} = \lim_{x \to 0} \frac x0.
$$

Having replaced $\cos x$ by its linear approximation, the denominator equals 0. We begin to suspect that this function behaves badly, but it is hard to draw a conclusion from this computation.

(*Translator's note: in part (a) the original says “recall that the quadratic approximations are”; given the intent of the problem and the formulas listed, it should be “linear approximations”, and the translation has been corrected.*)

**b)** The quadratic approximations of $\sin x$ and $\cos x$ near $x = 0$ are

$$
\cos x \approx 1 - \frac12x^2, \qquad \sin x \approx x.
$$

So

$$
\lim_{x \to 0} \frac{\sin x}{1 - \cos x} \approx \lim_{x \to 0} \frac{x}{1 - \left(1 - \frac12x^2\right)} = \lim_{x \to 0} \frac{x}{\frac12x^2} = \lim_{x \to 0} \frac2x.
$$

Now we can see that as $x$ approaches 0, the denominator of $\dfrac{\sin x}{1 - \cos x}$ goes to 0 faster than the numerator, so this function “blows up” near $x = 0$ (approaching $x \to 0^+$ as $+\infty$, and $x \to 0^-$ as $-\infty$).

</details>
