# Curve Sketching (Part 1): Polynomials and Rational Functions

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Curve Sketching

**Goal**: To draw the graph of $f$ using information about whether $f'$ and $f''$ are positive or negative. We want the graph to be qualitatively correct, but not necessarily to scale.

**WARNING**: Don't abandon your precalculus skills and common sense — you already know a lot about graphing functions; calculus just fills in the gaps.

The first principle is that if $f'$ is positive, then $f$ is increasing. In other words, if the tangent line is pointing up, the function is going up too. Similarly, if the derivative of $f$ is negative, then $f$ is decreasing.

The second principle is just a second order effect of the same type. If $f''$ is positive, that means that $f'$ is increasing. This is just the first principle applied to the second derivative; $f''$ is the derivative of $f'$.

Figure 1 shows the graph of a function for which the second derivative is positive. You can see from the tangent lines sketched on the graph that their slopes increase from negative on the left to positive on the right. We say that curves with this shape are **concave up**.

Similarly, if $f'' < 0$, then $f'$ is decreasing and the graph of $f$ is **concave down**.

> Figure 1: $f$ is concave up: as $x$ increases, the slope of the tangent line goes from negative (on the left) through 0 (at the bottom of the valley) to positive (on the right).

## Clip 2: Example: 3x-x3

**Example 1**: Sketch the graph of $f(x) = 3x - x^3$.

First, we note that:

$$
f'(x) = 3 - 3x^2 = 3(1 - x)(1 + x).
$$

We can see that if $-1 < x < 1$, both $(1 - x)$ and $(1 + x)$ are positive, so $f'(x)$ must also be positive, so $f$ is increasing (by our first principle).

When $x > 1$, $f'(x) < 0$ and $f$ is decreasing. When $x < -1$, $(1 - x)$ is positive and $(1 + x)$ is negative, so $f'(x) = 3(1 - x)(1 + x)$ is negative and $f$ is decreasing.

> Figure 1: Turning points of $f(x) = 3x - x^3$: the points $-1$ and $1$ marked on a number line, with three slanted segments "down, up, down" drawn above them in order.

We get a rough schematic of the graph of the function by drawing a number line at the bottom of our page, as shown in Figure 1. Above the interval from negative infinity to $-1$, draw a diagonal line slanting down and to the right — this is one of the intervals on which $f$ is decreasing. Above the interval from $-1$ to 1, draw a line slanting up and to the right — $f$ is increasing. Finally, draw a line slanting down and to the right above the interval from 1 to positive infinity. The resulting zigzag gives us an idea of what an accurately drawn graph might look like.

We immediately notice that two important features of the function lie at the points where the graph changes direction. These places where the derivative changes sign are **turning points** in the graph.

**Definition**: If $f'(x_0) = 0$, we call $x_0$ a **critical point** of $f$, and $y_0 = f(x_0)$ a **critical value** of $f$.

Our next step in understanding the graph of $f(x)$ is to plot the critical points and values of $f$. The critical points are $x = 1$ and $x = -1$; these are the values of $x$ for which $(x - 1)$ and $(x + 1)$ are zero. The critical values are $f(1) = 3 \cdot 1 - 1^3 = 2$ and $f(-1) = 3 \cdot (-1) - (-1)^3 = -2$.

We plot the two points $(-1, -2)$ and $(1, 2)$, which we know are on the graph of $f$. Because we know where $f'$ is positive and where it is negative, we also know that the graph decreases to $(-1, -2)$ and then starts to increase, and that it increases toward $(1, 2)$ and then starts to decrease. In other words, the graph is shaped like a smile near $(-1, -2)$ and like a frown near $(1, 2)$. (We could also learn this from the second derivative.)

If we notice that $f(0) = 0$, we can now guess what the entire graph might look like, but we still don't know for sure how far it decreases or increases to the left and right.

We can also notice that because all the powers of $x$ are odd, the function $f$ is odd: $f(-x) = 3(-x) - (-x)^3 = -3x + x^3 = -f(x)$. This means that if we can graph the function accurately for $x > 0$, we can reflect the graph through the origin to get a graph of the entire function.

(*Translator's note: The original says "reflect across the $y$-axis"; the graph of an odd function should be symmetric about the origin. This has been corrected in the translation.*)

In general, you should use precalculus skills to get information like "$f(0) = 0$" or "$f$ is odd" as much as you can.

The final detail we need to worry about is what happens at the "ends" of the graph. This topic is often neglected, but if you're using a graphing calculator or computer, this can be the hardest part of understanding the graph of a function.

We want to know what happens as $x \to \infty$ and as $x \to -\infty$. As $x \to \infty$, the value of $-x^3$ grows very rapidly while the value of $3x$ is much smaller. So:

$$
f(x) \approx -x^3 \to -\infty \qquad (x \to \infty).
$$

Similarly,

$$
f(x) \approx -x^3 \to \infty \qquad (x \to -\infty).
$$

We now know how far $f(x)$ increases or decreases as $x \to \pm\infty$ — it goes off toward infinity rather than, say, hugging the $x$-axis.

(*Translator's note: The original writes the second formula as $f(x) \approx x^3$; it should be $-x^3$. This has been corrected in the translation.*)

We now know a lot about the shape of the graph, but we can learn a little bit more about it by looking at the second derivative $f''(x) = -6x$. From this we learn that $f''(x) < 0$ when $x > 0$ and $f''(x) > 0$ when $x < 0$, so the graph is concave down to the right of the $y$-axis and concave up on the left. The value $x = 0$ is of interest not only because $f(0) = 0$, but also because it is an **inflection point** — a value $x_0$ for which $f''(x_0) = 0$ (and at which the concavity changes).

We can now combine everything we've learned to get something like the graph shown in Figure 2.

> Figure 2: Sketch of $y = 3x - x^3$: it passes through $(-\sqrt3, 0)$, $(-1, -2)$ (minimum), the origin (inflection point), $(1, 2)$ (maximum), and $(\sqrt3, 0)$; it goes to $+\infty$ at the left end and to $-\infty$ at the right end.

**Question**: What if the graph had a sharp point like the one in the schematic?

**Answer**: Points like that aren't called critical points, but they are very important. We'll talk about them later.

## Clip 3: Graphing a Rational Function

**Example**: Sketch the graph of $f(x) = \dfrac{x + 1}{x + 2}$.

What does the derivative of this function tell us about its graph? To save time, I'll tell you that

$$
f'(x) = \frac{1}{(x + 2)^2}.
$$

The special thing about this example is that $f'(x) \ne 0$, i.e. there are no values of $x_0$ for which $f'(x_0) = 0$, and there are no critical points. If you've been trained that the first step in sketching graphs is to find out where the derivative is zero, you might be tempted to give up at this point. But we're not going to give up — can you think of anything you'd like to try here?

**Student**: Find values of $x$ where $f$ is undefined.

That's a sophisticated way of putting the point that I want to make, which is that we should go back to our precalculus skills and just plot points.

It turns out that the most important point to plot is the one that's not there: the point with x-coordinate $-2$. This is what was just suggested — this is a point where the function is not defined.

If we try to compute $f(-2)$, we find that we can't, because that makes the denominator 0. Instead, we'll look at the limit as $x$ approaches $-2$ from the left and from the right. We'll write $a^+$ for "a number $x$ that is a little bit bigger than $a$" to make these limits easier to talk about:

$$
\lim_{x \to -2^+} f(x) = f(-2^+) = \frac{-2 + 1}{(-2)^+ + 2} = \frac{-1}{0^+} = -\infty.
$$

We see that the limit comes down to dividing $-1$ by a very small positive number; the result of this division is a very large negative number. From the other direction, we get:

$$
\lim_{x \to -2^-} f(x) = f(-2^-) = \frac{-2 + 1}{(-2)^- + 2} = \frac{-1}{0^-} = +\infty.
$$

This tells us what the graph of the function is doing near $x = -2$. We could evaluate the function at any point; this was the most interesting point.

Our next step is to consider the "ends" of the graph, where $x \to +\infty$ and $x \to -\infty$. This tells us what happens to the left and right of the "screen" of our graph, just as the previous calculation told us what was happening above and below.

A simple algebraic trick makes it easy to see what will happen to the value of $f(x)$ as $x \to \pm\infty$:

$$
f(x) = \frac{x + 1}{x + 2} = \frac{x + 1}{x + 2} \cdot \frac{1/x}{1/x} = \frac{1 + \frac1x}{1 + \frac2x}, \qquad \lim_{x \to \pm\infty} f(x) = \frac11 = 1.
$$

As $x$ gets huge, the values of $\frac1x$ and $\frac2x$ approach 0. We could abbreviate this conclusion as $f(\pm\infty) = 1$.

To draw the graph, we use **asymptotes**: there's a horizontal asymptote at $y = 1$ and a vertical one at $x = -2$. We use dotted lines to sketch these asymptotes so that we won't confuse them with the sketch of our graph, as in Figure 1.

> Figure 1: The axes and the asymptotes (the dotted lines $y = 1$ and $x = -2$).

The fact that $\displaystyle\lim_{x \to -2^+} f(x) = -\infty$ tells us that the graph plunges down as it approaches $x = -2$ from the right. As $x$ approaches $-2$ from the left, the graph goes up toward positive infinity on the other side of the vertical asymptote. As $x$ approaches negative infinity, the graph gets closer and closer to the horizontal asymptote $y = 1$, as it does when $x \to +\infty$.

We can almost finish this graph now, but there's one outstanding question: how do we know whether the graph crosses the line $y = 1$ or not?

**Student**: It can't dip below the line because there are no critical points.

That's exactly right. Because $f'$ is never 0, the graph of $f$ can't double back on itself, because the graph can't have any horizontal tangent lines.

We've practically got the entire graph now. We could improve it by adding details like the exact $x$- and $y$-intercepts, but we already understand the qualitative behavior of this function.

Let's look at the sign of the first derivative of the function to double check our graph. To compute the derivative, we can use the following algebraic trick:

$$
f(x) = \frac{x + 1}{x + 2} = \frac{(x + 2) - 1}{x + 2} = 1 - \frac{1}{x + 2} = 1 - (x + 2)^{-1}.
$$

> Figure 2: Sketch of $y = \dfrac{x + 1}{x + 2}$: a curve that rises from $-\infty$ to the right of $x = -2$ and approaches $y = 1$, and a curve that rises from near $y = 1$ to $+\infty$ on the left of $x = -2$.

So $f'(x) = 0 + (x + 2)^{-2} = \dfrac{1}{(x + 2)^2}$ for $x \ne -2$. (This calculation also shows us that the graph of $f(x)$ is a hyperbola similar to the graph of $\frac1x$.)

We can see from our graph that $f(x)$ is increasing from negative infinity to $-2$ and from $-2$ to positive infinity, so $f'(x)$ must be positive. The derivative we calculated is always positive, so we've successfully checked that result.

Despite the fact that we know that $f$ is increasing on $(-\infty, -2)$ and $(-2, \infty)$, we shouldn't think that $f$ is increasing for all $x$. There's a break at $x = -2$, which is the most important feature of the function.

The second derivative of $f(x)$ is:

$$
f''(x) = \frac{-2}{(x + 2)^3} \qquad (x \ne -2).
$$

This is negative when $(x + 2)^3$ is positive, so $f''(x) < 0$ when $x > -2$, and the graph is concave down on the interval $(-2, \infty)$. The second derivative is positive when $(x + 2)^3$ is negative, so the graph is concave up on the interval $(-\infty, -2)$. Again, this agrees with the graph we have drawn. It also confirms that the graph doesn't "wiggle".

(*Translator's note: In this paragraph, the original prints $x = -2$ as $x = 2$ in several places, and one sign in the formula for the derivative is also misprinted. These have been corrected in the translation.*)

**Question**: Are we defining "increasing" to mean that the first derivative is positive?

**Answer**: No. Whenever $f'$ is positive, the function is increasing; but it's possible for the function to be increasing even when $f'$ is 0 at some points (for example, $x^3$ at $x = 0$).
