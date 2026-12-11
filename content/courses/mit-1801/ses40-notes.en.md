# Separation of Variables

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: dy/dx=f(x)

We'll solve our first, very simple, example using the method of separation of variables. We start by multiplying both sides by $dx$:

$$
dy = f(x)\,dx.
$$

Then integrate both sides:

$$
\int dy = \int f(x)\,dx.
$$

The antiderivative of $dy$ is just $y$, so we get:

$$
y = \int f(x)\,dx,
$$

as we did before.

## Clip 2: Differential Equations and Slope, Part 1

Suppose the tangent line to a curve at each point $(x, y)$ on the curve is twice as steep as the ray from the origin to that point. Find a general equation for this curve. (See Figure 1.)

> Figure 1: The slope of the tangent line (red) is twice the slope of the ray from the origin to the point $(x, y)$.

This type of problem can be described very succinctly using differential equations. The slope of the tangent line is $\dfrac{dy}{dx}$. The slope of the ray from $(0, 0)$ to $(x, y)$ is $\dfrac yx$. Since the slope of the tangent line is twice the slope of the ray, we get the differential equation:

$$
\frac{dy}{dx} = 2\left(\frac yx\right).
$$

We only have one method for solving differential equations; use it:

$$
\begin{aligned}
\frac{dy}{dx} &= 2\frac yx \\
\frac{dy}{y} &= \frac{2\,dx}{x} && (\text{separate variables}) \\
\int \frac{dy}{y} &= \int \frac2x\,dx && (\text{integrate both sides}) \\
\ln|y| &= 2\ln|x| + c && (\text{antidifferentiate}) \\
e^{\ln|y|} &= e^{2\ln|x| + c} = e^c\left(e^{\ln|x|}\right)^2 && (\text{Solve for } y \text{ alone}) \\
|y| &= e^cx^2 && (e^{2\ln|x|} = x^2).
\end{aligned}
$$

There is an absolute value in this solution. When $y > 0$ we get $y = e^cx^2$; when $y < 0$ we get $y = -e^cx^2$. Based on prior experience we guess that the solution will be $y = ax^2$, where $a = \pm e^c$ or $a = 0$.

Because we divided by $y$ in our calculations our solution doesn't include the case in which $a = 0$ and $y = 0x^2$. Graph the equation $y = 0$ and confirm that at each point on the graph the slope of the tangent line is twice the slope of the ray joining that point to the origin (both are 0); this confirms that $y = 0x^2$ is a solution.

We conclude that the general solution to the problem is:

$$
y = ax^2,
$$

where $a$ could be positive, negative or zero. Some possible solutions include:

$$
y = x^2\ (a = 1), \quad y = 2x^2\ (a = 2), \quad y = -x^2\ (a = -1), \quad y = 0\ (a = 0), \quad y = -2x^2\ (a = -2), \quad y = 100x^2\ (a = 100).
$$

Some representatives of this family of curves are shown in black in Figure 2.

> Figure 2: A family of parabolas (shown in black): various $y = ax^2$ opening upward and downward.

If we want to check our work, we can do so by taking the derivative:

$$
y = ax^2 \;\Longrightarrow\; \frac{dy}{dx} = 2ax.
$$

Since $2ax = 2\dfrac{ax^2}{x}$, we have $\dfrac{dy}{dx} = \dfrac{2y}{x}$. This works for $a > 0$, $a < 0$ and $a = 0$, so this solution is valid for all those values of $a$.

**Warning**: Notice that in the equation $\dfrac{dy}{dx} = \dfrac{2y}{x}$, the expression $\dfrac{2y}{x}$ is undefined at $x = 0$. As you can see from Figure 2, knowing the value of the function and its derivative at $x = 0$ doesn't tell us how the function will behave elsewhere. This is bad—for one thing, it contradicts our understanding of linear approximation.

What goes wrong is that the rate of change is not specified when $x = 0$. If you think carefully about what this function is doing, it could follow one branch when $x < 0$ and a completely different branch when $x > 0$. That's a very subtle point; you won't be asked to discuss this problem in your homework, but you should be aware that when $x$ is equal to zero there's a problem for this differential equation.

(*Translator's note: In the original text, one of the solutions listed is misprinted as $y = -2y^2$; it should be $y = -2x^2$, and the translation has been corrected.*)

## Clip 3: Differential Equations and Slope, Part 2

Find the curves that are perpendicular to the parabolas $y = ax^2$ from the previous example.

We get a new differential equation from the one in the last example by using the fact that if a line has slope $m$, a line perpendicular to it will have slope $-\dfrac1m$:

$$
\text{slope of the curve} = \frac{dy}{dx} = -\frac{1}{\text{slope of the parabola}} = -\frac{1}{2y/x} = \frac{-x}{2y}.
$$

Separate variables:

$$
2y\,dy = -x\,dx.
$$

Take the antiderivative:

$$
\int 2y\,dy = \int -x\,dx \;\Longrightarrow\; y^2 = -\frac{x^2}{2} + c.
$$

So the general solution to this differential equation is:

$$
y^2 + \frac{x^2}{2} = c.
$$

This describes a family of **ellipses**. The $y$-semi-minor axis of these ellipses has length $\sqrt c$ and the $x$-semi-major axis has length $\sqrt{2c}$; the ratio of the $x$-semi-major axis to the $y$-semi-minor axis is $\sqrt2$ (see Figure 1).

Unlike last time, this solution only works when $c > 0$. For some problems your constant parameter can be any real value; for some it can't.

Separation of variables leads to implicit formulas for $y$, but in this case you can solve for $y$:

$$
y = \pm\sqrt{c - \frac{x^2}{2}}.
$$

Writing the solution in this form brings an important point to our attention—the equation of an ellipse does not describe a function! The explicit solution gives you functions that describe the top and bottom halves of the ellipses.

The explicit solution also suggests that there's a problem when $y = 0$ and $x = \pm\sqrt{2c}$. Here the ellipse has a vertical tangent line; also the explicit solution isn't defined for $|x| > \sqrt{2c}$. This makes sense when we consider the fact that $\dfrac{dy}{dx} = \dfrac{-x}{2y}$. When $y = 0$ the slope of the tangent line to the curve should be infinite.

> Figure 1: The curves perpendicular to the parabolas are ellipses: a family of ellipses centered at the origin and longer in the horizontal direction, orthogonal everywhere to the family of parabolas from the previous segment.
