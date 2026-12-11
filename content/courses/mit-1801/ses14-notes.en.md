# Examples of Implicit Differentiation

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Slope of Tangent to Circle: Direct

A circle of radius 1 centered at the origin consists of all points $(x, y)$ for which $x^2 + y^2 = 1$. This equation does not describe a function of $x$ (i.e. it cannot be written in the form $y = f(x)$). Indeed, any vertical line drawn through the interior of the circle meets the circle in two points — every $x$ has two corresponding $y$ values. Let's see what goes wrong if we attempt to solve the equation of a circle for $y$ in terms of $x$:

$$
x^2 + y^2 = 1 \;\Longrightarrow\; y^2 = 1 - x^2 \;\Longrightarrow\; y = \pm\sqrt{1 - x^2}.
$$

This still isn't a function because we get two choices for $y$ — positive or negative. However, we do get a function if we look just at the positive case (i.e. at just the top half of the circle), and we can then find $\dfrac{dy}{dx}$, which will be the slope of a line tangent to the top half of the circle.

To compute this derivative, we first convert the square root into a fractional exponent so that we can use the rule from the previous example:

$$
y = \sqrt{1 - x^2} = (1 - x^2)^{1/2}.
$$

Next, we need to use the chain rule to differentiate $y = (1 - x^2)^{1/2}$. The outside function is $u^{1/2}$ and the inside function is $1 - x^2$, so the chain rule tells us that $\dfrac{dy}{dx} = \dfrac{dy}{du}\dfrac{du}{dx}$:

$$
\frac{dy}{dx} = \frac12u^{-1/2} \cdot (-2x) = -x(1 - x^2)^{-1/2} = \frac{-x}{\sqrt{1 - x^2}}.
$$

If we want, we can use the fact that $y = \sqrt{1 - x^2}$ to rewrite this as $y' = -x/y$.

We conclude that the slope of the line tangent to a point $(x, y)$ on the top half of the unit circle is $-x/y$.

## Clip 2: Slope of Tangent to Circle: Implicit

We just finished calculating the slope of the line tangent to a point $(x, y)$ on the top half of the unit circle. In this calculation we started by solving the equation $x^2 + y^2 = 1$ for $y$, chose one “branch” of the solution to work with, then used the chain rule, the power rule and some algebra of exponents to compute the derivative $\dfrac{dy}{dx} = -\dfrac xy$.

We'll now see how we could have used implicit differentiation to do the same calculation much more easily. In fact, we'll find the slope of a line tangent to **any** point on the unit circle.

We don't need to solve for $y$ — we can just apply the operator $\dfrac{d}{dx}$ to both sides of the original equation:

$$
\frac{d}{dx}\left(x^2 + y^2\right) = \frac{d}{dx}(1) \;\Longrightarrow\; \frac{d}{dx}(x^2) + \frac{d}{dx}(y^2) = 0.
$$

We can easily take the derivative of the first term. For the second term, applying the chain rule with the inside function $y$ and the outside function $u^2$ gives us:

$$
2x + 2y\frac{dy}{dx} = 0 \;\Longrightarrow\; 2y\frac{dy}{dx} = -2x \;\Longrightarrow\; \frac{dy}{dx} = -\frac xy.
$$

This is the same answer, but we didn't have to restrict ourselves to just the top half of the circle or use any square roots. Implicit differentiation made this calculation much easier.

## Clip 3: Example: y4+xy2-2=0

How would we find $y' = \dfrac{dy}{dx}$ if $y^4 + xy^2 - 2 = 0$?

We could use a trick to solve this explicitly for $y$ — think of the above equation as a quadratic equation in the variable $y^2$ then apply the quadratic formula:

$$
y^2 = \frac{-x \pm \sqrt{x^2 + 8}}{2}, \qquad\text{so}\qquad y = \pm\sqrt{\frac{-x \pm \sqrt{x^2 + 8}}{2}}.
$$

Since we see $\pm$ twice in this equation, there are four possible branches to consider. This means that to be thorough we'd want to compute four different derivatives. This is a lot of work.

(*Translator's note: since $y^2 \ge 0$, the inner $\pm$ can in fact only take the positive sign, so only two of the branches are actually valid; the conclusion is unchanged, though: solving explicitly is cumbersome.*)

Instead, we can compute $\dfrac{dy}{dx}$ using implicit differentiation. As always, we start by applying $\dfrac{d}{dx}$ to both sides:

$$
\begin{aligned}
\frac{d}{dx}(y^4 + xy^2 - 2) &= \frac{d}{dx}0 \\
\frac{d}{dx}(y^4) + \frac{d}{dx}(xy^2) - \frac{d}{dx}2 &= 0 \\
4y^3\frac{dy}{dx} + \left(y^2 + x \cdot 2y\frac{dy}{dx}\right) - 0 &= 0 \\
4y^3\frac{dy}{dx} + 2xy\frac{dy}{dx} &= -y^2 \\
(4y^3 + 2xy)\frac{dy}{dx} &= -y^2 \\
\frac{dy}{dx} &= \frac{-y^2}{4y^3 + 2xy}.
\end{aligned}
$$

In lecture Professor Jerison used the shorthand $y'$ for the derivative; here we use $\dfrac{dy}{dx}$ to make it clear that we are differentiating with respect to $x$.
