# Optimization Problems

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Maxima and Minima Using Graphs

Suppose you have a function like the one in Figure 1. Find the maximum value of the function. Then find the minimum.

To find the maximum value the function could output, we look at the graph and find the highest point. To find the lowest possible value we find the lowest point on the graph.

> Figure 1: Search for max and min among critical points and endpoints: the graph reaches its highest point (max) at a critical point, while the lowest point (min) is at an endpoint.

If you have a sketch, it is very easy to find the max and the min. The problem is that the sketch is a lot of work. We don't want to do all that work every single time we need to find a maximum and minimum. Our goal is to use shortcuts; all we need to know is whether the graph is up or down.

**Key to finding maxima and minima:** We only need to look at **critical points**, **endpoints**, and **points of discontinuity**.

Looking back at our graph of $f(x) = \dfrac{x}{\ln x}$, we see five places to look for maxima and minima: $x = 0^+$, $x = 1^-$, $x = 1^+$, $x = e$ and $x = \infty$. Of these five points, only one is a critical point; we can't allow ourselves to forget about endpoints and points of discontinuity.

## Clip 2: Maximum Area of Two Squares

Consider a wire of length 1, cut into two pieces. Bend each piece into a square. We want to figure out where to cut the wire in order to enclose as much area in the two squares as possible.

In all of these problems you start with a "bunch of words"—a story problem. The two main tasks in starting the problem are to **draw a diagram** and to **pick variables**.

> Figure 1: Two pieces of wire enclose two squares: the wire runs from 0 to 1 and is cut at $x$; the first square has side length $\frac14x$, and the second $\frac14(1 - x)$.

If we cut the wire so that one piece has length $x$, the other piece will have length $1 - x$. We know that we're bending these pieces of wire into squares, so we can add those squares to our diagram. The first square will have sides of length $\dfrac x4$, and the second square will have sides of length $\dfrac{1 - x}{4}$.

We want to find a maximum area, so we'll need formulas for the areas of these squares. The first square's area is $\dfrac{x^2}{16}$, and the second square has area $\left(\dfrac{1 - x}{4}\right)^2$. The total area is

$$
A = \left(\frac x4\right)^2 + \left(\frac{1 - x}{4}\right)^2 = \frac{x^2}{16} + \frac{(1 - x)^2}{16}.
$$

Most calculus students' instinct at this point is to find the critical points—the values $x_0$ for which $A'(x_0) = 0$. We can do that now if you like:

$$
A' = \frac{2x}{16} + \frac{2(1 - x)}{16}(-1) = \frac x8 - \frac18 + \frac x8 = \frac{2x - 1}{8}.
$$

$$
A' = 0 \;\Longrightarrow\; 2x - 1 = 0 \;\Longrightarrow\; x = \frac12.
$$

So $x = \frac12$ is a critical point, with critical value

$$
A\left(\frac12\right) = \left(\frac{1/2}{4}\right)^2 + \left(\frac{1/2}{4}\right)^2 = \frac{1}{32}.
$$

We're not done yet, though. We still need to check the endpoints! The length $x$ of the first piece of wire has to satisfy $0 < x < 1$, so we should check the limits as $x$ approaches the endpoints. In this case we can find those limits just by plugging in values. At $x = 0$,

$$
A(0^+) = 0^2 + \left(\frac{1 - 0}{4}\right)^2 = \frac{1}{16}.
$$

At $x = 1$,

$$
A(1^-) = \left(\frac14\right)^2 + 0^2 = \frac{1}{16}.
$$

If we try to graph the function with the information we have now, we see that it starts at the point $\left(0, \frac{1}{16}\right)$, dips down to the point $\left(\frac12, \frac{1}{32}\right)$, then goes back up to $\left(1, \frac{1}{16}\right)$ (see Fig. 2).

> Figure 2: The graph of the area function: a parabola opening upward, with both ends at height $\frac{1}{16}$ and lowest point $\left(\frac12, \frac{1}{32}\right)$.

When we found the critical point we did not find the maximum enclosed area—the minimum area was achieved at $x = \frac12$. The maximum area is not achieved in $0 < x < 1$, but it is achieved at $x = 0$ or 1. The maximum corresponds to using the whole length of wire for one square.

**Moral:** If you don't pay attention to what the function looks like you may find the worst answer, rather than the best one.

We conclude that the least area enclosed by the two squares is $\frac{1}{32}$, when $x = \frac12$; i.e. when the two squares are equal. The greatest area enclosed is $\frac{1}{16}$ when $x = 0$ or $x = 1$, and there is only one square.

**Commonly asked questions:**

**What is the minimum?** It's the minimum value $\frac{1}{32}$.

**Where is the minimum?** It's at the critical point $x = \frac12$.

These are two different questions. Be sure to answer the correct one; you may get so involved in doing the calculus to find $\frac12$ that you forget to find the minimum value $\frac{1}{32}$. Both the critical point and the critical value are important; together they form the point on the graph $\left(\frac12, \frac{1}{32}\right)$ where it turns around.

There are many more and less precise ways to ask these questions. You'll have to do your best to understand what the questions (and answers) mean from the context of the question or example.

**Question:** Since the goal was to enclose as much area as possible, why did we find the minimum area?

**Answer:** The reason is that when we go about our procedure of looking for the least or the most, we'll automatically find both. We won't know which one is which until we compare values. It's actually to your advantage to figure out both the maximum and minimum whenever you answer such a question; otherwise you won't understand the behavior of the function very well.

**Question:** Could we also use the second derivative test here?

**Answer:** Yes, and we're going to see an example of the second derivative test soon. We could also look at the equation of $A(x)$ and notice that the graph must be a parabola that opens upward.
