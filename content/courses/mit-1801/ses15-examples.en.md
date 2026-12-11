# Worked Example: Derivative of the Square Root Function

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

a) Use implicit differentiation to find the derivative of the inverse of $f(x) = x^2$ for $x > 0$.

b) Check your work by finding the inverse explicitly and then taking its derivative.

<details>
<summary>Solution</summary>

If you're having trouble with this problem, it may help to review Professor Jerison's example of the derivative of the arctangent function.

**a)** We wish to find $y' = \dfrac{dy}{dx}$ where $y = f^{-1}(x)$ and $f(x) = x^2$. Our goal is to practice using implicit differentiation, so instead of finding $f^{-1}(x)$ right away we will follow the steps outlined in lecture.

We start with our statement $y = f^{-1}(x)$ and apply the function $f$ to both sides:

$$
y = f^{-1}(x) \;\Longrightarrow\; f(y) = f(f^{-1}(x)) \;\Longrightarrow\; y^2 = x.
$$

Next, we differentiate both sides of the equation, then solve for $y'$:

$$
\frac{d}{dx}y^2 = \frac{d}{dx}x \;\Longrightarrow\; 2yy' = 1 \;\Longrightarrow\; y' = \frac{1}{2y}.
$$

This gives us an expression describing $y'$ in terms of $y$. We return to our equation $y^2 = x$ to rewrite it in terms of $x$. Remembering that $x > 0$, we find $y = \sqrt{x}$. Plugging this in to our equation for $y'$ we get:

$$
y' = \frac{1}{2y} = \frac{1}{2\sqrt{x}}.
$$

We conclude that if $f(x) = x^2$, the derivative of $f^{-1}$ is $\dfrac{1}{2\sqrt{x}}$.

**b)** If $f(x) = x^2$ then $f^{-1}(x) = \sqrt{x}$ for $x > 0$.

$$
\frac{d}{dx}\sqrt{x} = \frac{d}{dx}x^{1/2} = \frac12x^{-1/2} = \frac{1}{2\sqrt{x}}.
$$

</details>
