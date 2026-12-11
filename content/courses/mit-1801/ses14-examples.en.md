# Worked Example: Implicit Differentiation and the Chain Rule

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The chain rule tells us that

$$
\frac{d}{dx}(f \circ g) = \frac{df}{dg}\frac{dg}{dx}.
$$

While implicitly differentiating an expression like $x + y^2$ we use the chain rule as follows:

$$
\frac{d}{dx}(y^2) = \frac{d(y^2)}{dy}\frac{dy}{dx} = 2yy'.
$$

Why can we treat $y$ as a function of $x$ in this way?

> Figure 1: The hyperbola $y^2 - x^2 = 1$: its upper and lower branches pass through $(0, 1)$ and $(0, -1)$ respectively, and open upward and downward.

Consider the equation $y^2 - x^2 = 1$, which describes the hyperbola shown in Figure 1. We cannot write $y$ as a function of $x$; but if we start with a point $(x, y)$ on the graph and then change its x coordinate by sliding the point along the graph, its y coordinate will be constrained to change as well. The change in $y$ is implied by the change in $x$ and the constraint $y^2 - x^2 = 1$. Thus, it makes sense to think about $y' = \dfrac{dy}{dx}$, the rate of change of $y$ with respect to $x$.

Given that $y^2 - x^2 = 1$:

a) Use implicit differentiation to find $y'$.

b) Check your work by using Figure 1 to estimate the slope of the tangent line to the hyperbola when $y = -1$ and when $x = 1$.

c) Check your work for $y > 0$ by solving for $y$ and using the direct method to take the derivative.

<details>
<summary>Solution</summary>

**a)** We differentiate both sides of the equation $y^2 - x^2 = 1$ to get:

$$
2yy' - 2x = 0 \;\Longrightarrow\; 2yy' = 2x \;\Longrightarrow\; y' = \frac{2x}{2y} = \frac xy.
$$

**b)** From the graph, we see that when $y = -1$, $x = 0$, so $y' = x/y = 0$. This agrees with the fact that the tangent line to the graph is horizontal at the point $(0, -1)$.

When $x = 1$, $y^2 = 2$, so $y = \pm\sqrt2$. At the point $(1, \sqrt2)$ the slope of the tangent line is $y' = x/y = 1/\sqrt2 \approx 0.71$, and at $(1, -\sqrt2)$ the slope of the tangent line is approximately $-0.71$. Measuring the slopes of the tangent lines from the graph confirms these values.

(*Translator's note: the original gives the point as $(-1, 0)$, which should be $(0, -1)$; the original also estimates $1/\sqrt2$ as about $2/3$, while we have written the more accurate value 0.71.*)

**c)** We start by solving for $y$:

$$
y^2 - x^2 = 1 \;\Longrightarrow\; y^2 = 1 + x^2 \;\Longrightarrow\; y = \pm\sqrt{1 + x^2}.
$$

We're told to consider the case $y > 0$, in which $y = \sqrt{1 + x^2} = (1 + x^2)^{1/2}$:

$$
\frac{d}{dx}(1 + x^2)^{1/2} = \frac12(1 + x^2)^{-1/2} \cdot 2x = \frac{x}{\sqrt{1 + x^2}} = \frac xy.
$$

We conclude that for $y > 0$, differentiating directly gives the same result as implicit differentiation.

</details>
