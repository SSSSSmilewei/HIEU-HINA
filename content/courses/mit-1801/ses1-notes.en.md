# Introduction to Derivatives

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to 18.01

Welcome back to 18.01. Today we're getting started with what we're calling Unit One, and its topic is **differentiation**. Let me first tell you briefly what's in store for the next couple of weeks.

The main topic today is: what is a derivative? We're going to look at this from several different points of view, and the first one is the geometric interpretation. We'll also talk about a physical interpretation of what a derivative is.

Then there's something else which is maybe the reason why calculus is so fundamental, and why we always start with it in most science and engineering schools: the importance of derivatives to all measurements. That means pretty much every place—in science, in engineering, in economics, in political science, in polling, and in lots of commercial applications.

In this unit we're also going to explain how to differentiate anything: how to differentiate any function you know. That's kind of a tall order, but by the end of this unit you'll be able to take the derivative of some messy function like $f(x) = e^{x \arctan x}$.

All right, let's get started.

## Clip 2: Geometric Interpretation of Differentiation

> Figure 1: Two points $P$ (with horizontal coordinate $x_0$) and $Q$ (with horizontal coordinate $x_0 + \Delta x$) on the graph of $f(x)$; the secant line connects $P$ and $Q$, and the tangent line touches the graph at $P$.

The **derivative** of $f(x)$ at $x = x_0$ is the slope of the tangent line to the graph of $f(x)$ at the point $(x_0, f(x_0))$. But what is a tangent line?

- It is **not** simply a line that intersects the graph at just one point.
- It is the **limit** of the secant line connecting a point $P = (x_0, f(x_0))$ on the graph to a point $Q$, as $Q$ approaches $P$.

The tangent line meets the graph at $(x_0, f(x_0))$; the tangent line's slope matches the direction of the graph at that point. The tangent line is the line that best fits the graph at that point.

Given the graph of a function, it's not hard to draw its tangent line. But we want to do calculations with tangent lines, so we need a way of **computing** them.

How do we compute the equation of the tangent line to the graph of a function $f(x)$ at the point $P = (x_0, y_0)$? We know that any line passing through the point $(x_0, y_0)$ with slope $m$ has the equation $y - y_0 = m(x - x_0)$, so abstractly speaking, we already know the equation of the tangent line.

To get the specific equation of this line, we need to know the coordinates $x_0$ and $y_0$ of the point $P$. Given $x_0$, we substitute $x_0$ into the expression for $f(x)$ and find $y_0 = f(x_0)$. The second piece of information we need is the slope $m = f'(x_0)$, which we call the derivative of $f$.

**Definition**: The derivative $f'(x_0)$ of $f$ at $x_0$ is the slope of the tangent line to $y = f(x)$ at the point $P = (x_0, f(x_0))$.

## Clip 3: Limit of Secants

**The geometric definition of the derivative**: We are still looking for a computational method for finding the equation of a tangent line—how do we calculate the value of $m$?

In general, how do we know which lines are tangent lines and which are not?

> Figure 1: Same as above: the secant line $PQ$ on the graph of the function, together with the tangent line at $P$.

A **secant line** is a line connecting two points on a curve. If the two points are close enough together, the slope of the secant line is close to the slope of the curve. What we want is the slope $m$ of the tangent line—which equals the slope of the curve—and we find it by using the slopes of secant lines.

Let $PQ$ be a secant line on the graph of $f(x)$. By moving $Q$ closer and closer to $P$ and computing the slope of $PQ$ (which gets closer and closer to $m$), we can find the slope of the graph at $P$.

The tangent line is the limit of the secant line $PQ$ as $Q \to P$; here $P$ is fixed and $Q$ varies.

## Clip 4: Slope as Ratio

We're still thinking geometrically, but now we can use symbols and formulas in our calculations.

> Figure 1: The geometric definition of the derivative. The point $P = (x_0, f(x_0))$ and the point $Q = (x_0 + \Delta x, f(x_0 + \Delta x))$; the horizontal distance between them is $\Delta x$ and the vertical distance is $\Delta f$.

Start from the point $P = (x_0, f(x_0))$ and move to the right by a small horizontal distance $\Delta x$ (read "delta x", also called "the change in $x$"); this gives the point $Q = (x_0 + \Delta x, f(x_0 + \Delta x))$. These two points lie on a secant line of the graph of $f(x)$; let's compute the slope of this line. The vertical distance between $P$ and $Q$ is $\Delta f = f(x_0 + \Delta x) - f(x_0)$.

The slope of the secant line $PQ$ is "the rise over the run", that is, the ratio $\dfrac{\Delta f}{\Delta x}$. We said that the tangent line is the limit of the secant line; likewise, the slope of the tangent line is the limit of the slopes of the secant lines. In other words,

$$
m = \lim_{Q \to P} \frac{\Delta f}{\Delta x} = \lim_{\Delta x \to 0} \frac{\Delta f}{\Delta x}.
$$

## Clip 5: Main Formula

> Figure 1: Same as the previous clip.

We start from the point $P$ with coordinates $(x_0, f(x_0))$ on the graph of $y = f(x)$, and then find the point $Q$ on the graph that sits $\Delta x$ units to the right of $P$; its coordinates must be $(x_0 + \Delta x, f(x_0 + \Delta x))$. Now we can write down the formula for the derivative:

$$
m = \underbrace{f'(x_0)}_{\text{the derivative of } f \text{ at } x_0} = \lim_{\Delta x \to 0} \frac{\Delta f}{\Delta x} = \lim_{\Delta x \to 0} \underbrace{\frac{f(x_0 + \Delta x) - f(x_0)}{\Delta x}}_{\text{difference quotient}}.
$$

This is the most important formula of Lecture 1, by far: we use it to compute the derivative $f'(x_0)$, that is, the slope of the tangent line to the graph at $P$. A machine equipped with this formula and the coordinates $(x_0, f(x_0))$ of $P$ can draw the tangent line to the graph of $y = f(x)$ at $P$.
