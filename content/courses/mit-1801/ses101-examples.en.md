# Worked Example: Hyperbolic Sine

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

In this problem we study the **hyperbolic sine** function

$$
\sinh x = \frac{e^x - e^{-x}}{2},
$$

reviewing techniques from several parts of the course.

a) Sketch the graph of $y = \sinh x$ by finding its critical points, points of inflection, symmetries, and limits as $x \to \infty$ and $-\infty$.

b) Give a suitable definition for $\sinh^{-1}x$ (the inverse hyperbolic sine) and sketch its graph, indicating the domain of definition.

c) Find $\dfrac{d}{dx}\sinh^{-1}x$.

d) Use your work to evaluate $\displaystyle\int \frac{dx}{\sqrt{a^2 + x^2}}$.

<details>
<summary>Solution</summary>

This problem provides a nice review of a variety of material covered in the course, and also explains why electronic integration tools frequently give answers that involve the hyperbolic sine function.

**a)** We need to test for symmetry, take derivatives, and take limits. We can perform these tasks in any order; here they're presented in the order they are listed in the problem.

To find the critical points of $\sinh x$ we take its first derivative and set it equal to zero:

$$
\frac{d}{dx}\sinh x = \frac{d}{dx}\frac12(e^x - e^{-x}) = \frac12(e^x + e^{-x}) = \cosh x.
$$

Because $e^x$ is always positive, the derivative of $\sinh x$ is never 0, so $\sinh x$ has no critical points.

To find points of inflection we set the second derivative equal to 0:

$$
\frac{d^2}{dx^2}\sinh x = \frac{d}{dx}\frac12(e^x + e^{-x}) = \frac12(e^x - e^{-x}) = \sinh x.
$$

The second derivative of $\sinh x$ equals 0 when $e^x = e^{-x}$, or when $x = 0$. To confirm that this is an inflection point, we test the value of the second derivative to the left and right of this point:

$$
y''(1) = \sinh(1) = \frac12(e^1 - e^{-1}) = \frac12\left(e - \frac1e\right) > 0,
$$

$$
y''(-1) = \sinh(-1) = \frac12(e^{-1} - e^1) = \frac12\left(\frac1e - e\right) < 0.
$$

(*Translator's note: the original here reads "$> 1$" and "$y'(-1) \ldots < 1$"; to identify an inflection point one must look at the sign of the second derivative, so these should be $y''(1) > 0$ and $y''(-1) < 0$, and we have corrected them in this translation.*)

We conclude that the graph of $y = \sinh x$ has no critical points and an inflection point at $x = 0$.

To find the symmetries of a function, we find the output of the function when $-x$ is input:

$$
\sinh(-x) = \frac12(e^{-x} - e^x) = -\frac12(e^x - e^{-x}) = -\sinh x.
$$

If $f(-x) = -f(x)$ we say that $f(x)$ is an odd function; the graph of $y = \sinh x$ is symmetric about the origin.

Recall that $\sinh x = \frac12(e^x - e^{-x})$. As $x$ approaches positive infinity, the value of $e^x$ approaches positive infinity and the value of $e^{-x}$ approaches zero:

$$
\lim_{x \to \infty} \sinh x = \infty.
$$

Similarly, as $x$ approaches $-\infty$ the value of $e^{-x}$ dominates and $e^x$ vanishes:

$$
\lim_{x \to -\infty} \sinh x = -\infty.
$$

We now have a good deal of information about the graph, including the values of $\sinh(1)$ and $\sinh(-1)$. In addition, we can easily determine that $\sinh(0) = 0$. Our graph will look something like:

> Figure: the graph of $y = \sinh x$: an always increasing curve through the origin, switching from concave to convex at the origin, with the left end approaching $-\infty$ and the right end approaching $+\infty$, shaped like a stretched "S".

**b)** While it's possible to find an algebraic expression for the inverse of $\sinh x$ ($\sinh^{-1}x = \ln\left(x + \sqrt{x^2 + 1}\right)$), it's not necessary for this problem.

We can tell from the graph of $\sinh x$ that the function is invertible (it is strictly increasing), so we can apply the definition of the inverse of a function:

$$
y = \sinh^{-1}x \text{ is the } x = \sinh y \text{ satisfying } y \text{ value}.
$$

The graph of $y = \sinh^{-1}x$ is the reflection of the graph of $y = \sinh x$ across the line $y = x$.

> Figure: the graph of $y = \sinh^{-1}x$: a curve through the origin, always increasing but at a slower and slower rate.

The domain of $\sinh^{-1}x$ is all real numbers.

**c)** To answer this we must review material from the first unit of the semester! We learned how to use implicit differentiation to find the derivative $\dfrac{dy}{dx}$ of the inverse of a function:

$$
y = \sinh^{-1}x \;\Longrightarrow\; \sinh y = x \;\Longrightarrow\; \frac{d}{dx}\sinh y = \frac{d}{dx}x \;\Longrightarrow\; (\cosh y)\frac{dy}{dx} = 1 \;\Longrightarrow\; \frac{dy}{dx} = \frac{1}{\cosh y}.
$$

At this point we wish to rewrite $\cosh y$ in terms of $x$. When dealing with trigonometric functions we could use a right triangle and the Pythagorean theorem for this task; here we must rely on hyperbolic trig identities. (If you need these identities on the final exam, they will be given to you.) Using the following identity, we can transform an expression in terms of $\cosh y$ to one in terms of $\sinh y = x$:

$$
\cosh^2t - \sinh^2t = 1 \;\Longrightarrow\; \cosh^2t = 1 + \sinh^2t \;\Longrightarrow\; \cosh t = \sqrt{1 + \sinh^2t} \quad (\cosh t > 0).
$$

Hence

$$
\frac{dy}{dx} = \frac{1}{\cosh y} = \frac{1}{\sqrt{1 + \sinh^2y}} = \frac{1}{\sqrt{1 + x^2}}.
$$

Noting that this expression is supposed to describe the slopes of the tangent lines to the graph of $\sinh^{-1}x$, we can get a rough idea of whether our calculation is correct.

**d)** The result of the previous part can be restated as

$$
\int \frac{dx}{\sqrt{1 + x^2}} = \sinh^{-1}x + c.
$$

When dealing with integrands of the form $\dfrac{dx}{\sqrt{a^2 + x^2}}$, this gives us an alternative to the trigonometric substitution $x = a\tan\theta$:

$$
\int \frac{dx}{\sqrt{a^2 + x^2}} = \int \frac{a\,du}{\sqrt{a^2 + (au)^2}} \quad (\text{substitute } x = au) = \int \frac{du}{\sqrt{1 + u^2}} = \sinh^{-1}u + c = \sinh^{-1}\left(\frac xa\right) + c.
$$

Note that this is much simpler than the computation using the substitution $x = a\tan\theta$.

</details>
