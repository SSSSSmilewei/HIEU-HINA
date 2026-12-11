# Examples of Derivatives

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Example 1: y=1/x

We'll find the derivative of the function $f(x) = \dfrac1x$. To do this we will use the formula

$$
f'(x_0) = \lim_{\Delta x \to 0} \frac{f(x_0 + \Delta x) - f(x_0)}{\Delta x}.
$$

Graphically, we will be finding the slope of the tangent line at an arbitrary point $\left(x_0, \dfrac{1}{x_0}\right)$ on the graph of $y = \dfrac1x$. (The graph of $y = \dfrac1x$ is a hyperbola in the same way that the graph of $y = x^2$ is a parabola.)

> Figure 1: The graph of $y = \dfrac1x$ (the branch in the first quadrant), with $x_0$ marked on the horizontal axis.

We start by computing the slope of the secant line:

$$
\begin{aligned}
\frac{\Delta f}{\Delta x} &= \frac{f(x_0 + \Delta x) - f(x_0)}{\Delta x} = \frac{\dfrac{1}{x_0 + \Delta x} - \dfrac{1}{x_0}}{\Delta x} \\
&= \frac{1}{\Delta x}\left[\frac{x_0 - (x_0 + \Delta x)}{x_0(x_0 + \Delta x)}\right] = \frac{1}{\Delta x}\left[\frac{-\Delta x}{x_0(x_0 + \Delta x)}\right] \\
&= \frac{-1}{x_0(x_0 + \Delta x)}.
\end{aligned}
$$

Next, we see what happens to the slopes of the secant lines as $\Delta x$ tends to zero:

$$
f'(x_0) = \lim_{\Delta x \to 0} \frac{\Delta f}{\Delta x} = \lim_{\Delta x \to 0} \frac{-1}{x_0(x_0 + \Delta x)} = \frac{-1}{x_0^2}.
$$

One thing to keep in mind when working with derivatives: it may be tempting to plug in $\Delta x = 0$ right away. If you do this, however, you will always end up with $\dfrac{\Delta f}{\Delta x} = \dfrac00$. You will always need to do some cancellation to get at the answer.

We've computed that $f'(x_0) = \dfrac{-1}{x_0^2}$. Is this correct? How might we check our work? First of all, $f'(x_0)$ is negative — as is the slope of the tangent line on the graph of $y = \dfrac1x$. Secondly, as $x_0 \to \infty$ (i.e. as $x_0$ grows larger and larger), the tangent line is less and less steep. So $\dfrac{1}{x_0^2}$ should get closer to 0 as $x_0$ increases, which it does.

**Question**: Explain again why $\displaystyle\lim_{\Delta x \to 0} \frac{-1}{x_0(x_0 + \Delta x)} = \frac{-1}{x_0^2}$?

**Answer**: The point $x_0$ could be any point; to look at the limit in a specific case, let's suppose $x_0 = 3$. We want to know the value of $\dfrac{-1}{3(3 + \Delta x)}$ as $\Delta x$ tends toward zero. As $\Delta x$ gets smaller and smaller, $3 + \Delta x$ gets closer and closer to 3, and so $\dfrac{-1}{3(3 + \Delta x)}$ gets closer and closer to $\dfrac{-1}{3 \cdot 3} = -\dfrac19$.

**Question**: Why is $\dfrac{\dfrac{1}{x_0 + \Delta x} - \dfrac{1}{x_0}}{\Delta x} = \dfrac{1}{\Delta x}\left[\dfrac{x_0 - (x_0 + \Delta x)}{x_0(x_0 + \Delta x)}\right]$?

**Answer**: There are two steps in this simplification. We factored out the $\Delta x$ that was in the denominator to become the $\dfrac{1}{\Delta x}$ “out front”. At the same time, we rewrote the difference of two fractions $\dfrac{1}{x_0 + \Delta x} - \dfrac{1}{x_0}$ using a common denominator.

This common denominator was $x_0(x_0 + \Delta x)$, which is just the product of the two denominators. To get the common denominator, we multiply the first fraction by $\dfrac{x_0}{x_0} = 1$ and the second by $\dfrac{x_0 + \Delta x}{x_0 + \Delta x}$. (Multiplying by 1 won't change its value, but can change the algebraic expression we use to describe that value.) After putting things over the common denominator, we're left with $\dfrac{x_0 - (x_0 + \Delta x)}{x_0(x_0 + \Delta x)}$.

## Clip 2: Harder Problem: Triangles Under the Graph of y=1/x

People say that calculus is hard, but the example we just saw — computing the derivative of $f(x) = \dfrac1x$ — was not very difficult. What makes calculus seem hard is the context calculus problems appear in. For example, the problem we are about to solve combines algebra, geometry and problem solving with calculus. Because we use calculus to solve it, it is “a calculus problem”. And although it is a harder problem, it's not the calculus that makes it hard.

So far all we've talked about is geometry, so our example problem must be geometric.

**Problem**: Find the area of the triangle formed by the $x$-axis, the $y$-axis and a tangent line to the graph of $y = \dfrac1x$.

> Figure 1: The graph of $y = \dfrac1x$ in the first quadrant, with the tangent line drawn at $x_0$; the tangent line and the two coordinate axes form a triangle.

We start by drawing a picture. As we draw the picture, we realize we've assumed that the triangle lies in the first quadrant. The solution we find might or might not depend on this assumption — we'll have to do some work later if we want to be sure it's true when $x$ and $\dfrac1x$ are negative.

Because the problem refers to a tangent line it is a calculus problem, but as you'll see, the calculus is the easy part.

The next step in our solution is labeling the picture. We label the graph $y = \dfrac1x$. We'd like to put some labels on the triangle, like the lengths of its sides, but we don't know how to find those numbers. What we do know is that the hypotenuse of the triangle is tangent to the graph, and we can label the point of tangency $\left(x_0, \dfrac{1}{x_0}\right)$ (which lets us label the points $(x_0, 0)$ and $(0, y_0)$ on the axes).

The area of a triangle is $\dfrac12 b \cdot h$, so we'd like to find the lengths of the base and height of this triangle. If we can find the x-coordinate of the point where the tangent line intersects the $x$-axis, we'll know the length of the base of the triangle. Similarly, finding the $y$-intercept of the tangent line will give us the triangle's height.

In order to find the two intercepts of the tangent line, we must first find the equation of the line. We start by writing down the “point-slope” form of the equation for a line:

$$
y - y_0 = m(x - x_0).
$$

The part of this problem that requires calculus is finding the slope $m$ of the tangent line. Luckily, we already did this calculation in the previous example: $m = -\dfrac{1}{x_0^2}$.

$$
y - y_0 = -\frac{1}{x_0^2}(x - x_0).
$$

We've finished all the calculus in the problem, but we still need to do some work to find the area of the triangle. The point $(x_0, y_0)$ is the point where the hypotenuse is tangent to the graph of $y = \dfrac1x$. We leave $x_0$ as is, and replace $y_0$ by $\dfrac{1}{x_0}$:

$$
y - \frac{1}{x_0} = -\frac{1}{x_0^2}(x - x_0).
$$

First we calculate the $x$-intercept of the tangent line, which will give us the length of the base of the triangle. The line crosses the $x$-axis when $y = 0$. Setting $y = 0$ in the equation for the tangent line, we get:

$$
\begin{aligned}
0 - \frac{1}{x_0} &= \frac{-1}{x_0^2}(x - x_0) \\
\frac{-1}{x_0} &= \frac{-1}{x_0^2}x + \frac{1}{x_0} \\
\frac{1}{x_0^2}x &= \frac{2}{x_0} \\
x &= x_0^2\left(\frac{2}{x_0}\right) = 2x_0.
\end{aligned}
$$

So, the $x$-intercept of this tangent line is at $x = 2x_0$.

Next we could find the $y$-intercept using a very similar calculation — replacing $x$ by 0 and solving for $y$ (because the $y$-intercept is the point on the line whose horizontal coordinate is 0). If we don't want to do the calculation all over again, or if we like using clever tricks to make problems easier, we can use the symmetry of the graph to take a short cut.

Since $y = \dfrac1x$ and $x = \dfrac1y$ are identical equations, the graph of $y = \dfrac1x$ is symmetric when $x$ and $y$ are exchanged. By symmetry, then, we could swap the $x$'s in the calculation above with the $y$'s to conclude that the $y$-intercept is at $y = 2y_0 = \dfrac{2}{x_0}$.

> Figure 2: The labeled triangle: the point of tangency $(x_0, y_0)$; the tangent line meets the $x$-axis at $2x_0$ and the $y$-axis at $2y_0$.

Finally,

$$
\text{area} = \frac12 b \cdot h = \frac12(2x_0)(2y_0) = 2x_0y_0 = 2x_0\left(\frac{1}{x_0}\right) = 2.
$$

Curiously, the area of the triangle is always 2, no matter where on the graph we draw the tangent line!

**Remark**: We call it “one variable calculus”, but we just used four variables: $x$, $y$, $x_0$ and $y_0$. We could have had more! This makes things complicated, and it's something that you'll have to get used to.

Another complicated thing that we do is **reuse variables**. In this problem, there are (at least) three different possible interpretations of the variable $y$. When we said $y = \dfrac1x$, we were thinking of $y$ as the vertical position of a point on the hyperbola. When we said $y - y_0 = \dfrac{-1}{x_0^2}(x - x_0)$ we were thinking of $y$ as the vertical position of a point on the tangent line. And when we said $y = 0$ we were talking about the vertical position of all the points on the $x$-axis. Once you've practiced calculus for a while you will know from context which meaning $y$ has, just as you can tell in conversation whether a person is saying “sea” or “see”. Until you reach that point, be sure you understand the meaning of an equation before using it in a calculation.

## Clip 3: Notation for Derivatives

Calculus, rather like English or any other language, was developed by several people. As a result, just as there are many ways to express the same thing, there are many notations for the derivative.

Since $y = f(x)$, it's natural to write

$$
\Delta y = \Delta f = f(x) - f(x_0) = f(x_0 + \Delta x) - f(x_0).
$$

We say “Delta y” or “Delta f” or the “change in $y$”.

If we divide both sides by $\Delta x = x - x_0$, we get two expressions for the difference quotient:

$$
\frac{\Delta y}{\Delta x} = \frac{\Delta f}{\Delta x}.
$$

Taking the limit as $\Delta x \to 0$, we get

$$
\frac{\Delta y}{\Delta x} \to \frac{dy}{dx} \quad (\text{Leibniz notation}), \qquad \frac{\Delta f}{\Delta x} \to f'(x_0) \quad (\text{Newton's notation}).
$$

In Leibniz' notation we might also write $\dfrac{df}{dx}$, $\dfrac{d}{dx}f$ or $\dfrac{d}{dx}y$. Notice that Leibniz' notation doesn't specify where you're evaluating the derivative. In the example of $f(x) = \dfrac1x$ we were evaluating the derivative at $x = x_0$.

Other, equally valid notations for the derivative of a function $f$ include $f'$ and $Df$.
