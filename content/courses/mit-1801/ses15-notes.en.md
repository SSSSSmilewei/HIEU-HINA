# Implicit Differentiation and Inverse Functions

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Derivative of the Inverse of a Function

One very important application of implicit differentiation is finding the derivatives of inverse functions.

We start with a simple example. We might simplify the equation $y = \sqrt{x}$ ($x > 0$) by squaring both sides to get $y^2 = x$. We could use function notation here to say that $y = f(x) = \sqrt{x}$ and $x = g(y) = y^2$.

In general, we look for functions $y = f(x)$ and $g(y) = x$ for which $g(f(x)) = x$. If this is the case, then $g$ is the **inverse function** of $f$ (we write $g = f^{-1}$), and $f$ is also the inverse function of $g$ (we write $f = g^{-1}$).

How are the graphs of a function and its inverse related? We start by graphing $f(x) = \sqrt{x}$. Next we want to graph the inverse of $f$, which is $g(y) = y^2 = x$ — but this is exactly the graph we just drew. To compare the graphs of the functions $f$ and $f^{-1}$, we have to exchange $x$ and $y$ in the equation for $f^{-1}$. So to compare $f(x) = \sqrt{x}$ to its inverse, we replace $y$'s with $x$'s and graph $g(x) = x^2$.

> Figure 1: The graphs of $f(x) = \sqrt{x}$ and $f^{-1}(x) = x^2$ ($x \ge 0$), together with the line $y = x$. The graph of $f^{-1}$ is the reflection of the graph of $f$ across the line $y = x$.

In general, if you have the graph of a function $f$, you can find the graph of $f^{-1}$ by exchanging the x- and y-coordinates of all the points on the graph. In other words, the graph of $f^{-1}$ is the reflection of the graph of $f$ across the line $y = x$.

This suggests that if $\dfrac{dy}{dx}$ is the slope of a line tangent to the graph of $f$, then

$$
\frac{dx}{dy} = \frac{1}{\dfrac{dy}{dx}}
$$

is the slope of a line tangent to the graph of $f^{-1}$. We could use the definition of the derivative and properties of inverse functions to turn this suggestion into a proof, but it is easier to prove using implicit differentiation.

Let's use implicit differentiation to find the derivative of the inverse function:

$$
y = f(x) \;\Longrightarrow\; f^{-1}(y) = x \;\Longrightarrow\; \frac{d}{dx}\bigl(f^{-1}(y)\bigr) = \frac{d}{dx}(x) = 1.
$$

By the chain rule,

$$
\frac{d}{dy}\bigl(f^{-1}(y)\bigr)\frac{dy}{dx} = 1,
$$

so

$$
\frac{d}{dy}\bigl(f^{-1}(y)\bigr) = \frac{1}{\dfrac{dy}{dx}}.
$$

Implicit differentiation allows us to find the derivative of the inverse function $x = f^{-1}(y)$ whenever we know the derivative of the original function $y = f(x)$.

## Clip 2: Derivative of the Arctan Function

Let's use our formula for the derivative of an inverse function to find the derivative of the inverse of the tangent function, $y = \tan^{-1} x = \arctan x$.

We simplify the equation by taking the tangent of both sides:

$$
y = \tan^{-1} x \;\Longrightarrow\; \tan y = \tan(\tan^{-1} x) \;\Longrightarrow\; \tan y = x.
$$

To get an idea of what to expect, we start by graphing the tangent function (see Figure 1). (As the source of the inverse function, we take only) the part of $\tan x$ on $-\dfrac{\pi}{2} < x < \dfrac{\pi}{2}$; its graph extends from negative infinity to positive infinity.

If we reflect the graph of $\tan x$ across the line $y = x$, we get the graph of $y = \arctan x$ (see Figure 2). Note that the function $\arctan x$ is defined for all values of $x$ from minus infinity to infinity, and $\displaystyle\lim_{x \to \infty} \tan^{-1} x = \frac{\pi}{2}$.

> Figure 1: The graph of the tangent function on $-\dfrac{\pi}{2} < x < \dfrac{\pi}{2}$, with vertical asymptotes at both ends.
>
> Figure 2: The graph of $\tan^{-1} x$, approaching the horizontal asymptotes $y = -\dfrac{\pi}{2}$ and $y = \dfrac{\pi}{2}$ at the left and right ends, respectively.

You may know that

$$
\frac{d}{dy}\tan y = \frac{d}{dy}\frac{\sin y}{\cos y} = \cdots = \frac{1}{\cos^2 y} = \sec^2 y.
$$

(If you haven't seen this before, it's a good exercise to verify it using the quotient rule!)

We can now use implicit differentiation to take the derivative of both sides of our original equation:

$$
\begin{aligned}
\tan y &= x \\
\frac{d}{dx}(\tan y) &= \frac{d}{dx}x \\
\frac{d}{dy}(\tan y)\frac{dy}{dx} &= 1 && (\text{chain rule}) \\
\left(\frac{1}{\cos^2 y}\right)\frac{dy}{dx} &= 1 \\
\frac{dy}{dx} &= \cos^2 y.
\end{aligned}
$$

Or equivalently, $y' = \cos^2 y$. Unfortunately, we want the derivative as a function of $x$, not of $y$. We must now plug in the original formula for $y$, which was $y = \tan^{-1} x$, to get $y' = \cos^2(\arctan x)$. This is a correct answer, but it can be simplified tremendously. We'll use some geometry to simplify it.

> Figure 3: A right triangle with an acute angle $y$; the side opposite it has length $x$, the adjacent side has length 1, and the hypotenuse has length $(1 + x^2)^{1/2}$.

In this triangle, $\tan y = x$, so $y = \arctan x$. The Pythagorean theorem tells us the length of the hypotenuse:

$$
h = \sqrt{1 + x^2},
$$

We can now compute

$$
\cos y = \frac{1}{\sqrt{1 + x^2}}.
$$

From this, we get:

$$
\cos^2 y = \left(\frac{1}{\sqrt{1 + x^2}}\right)^2 = \frac{1}{1 + x^2},
$$

so

$$
\frac{dy}{dx} = \frac{1}{1 + x^2}.
$$

In other words,

$$
\frac{d}{dx}\arctan x = \frac{1}{1 + x^2}.
$$

## Clip 3: Derivative of the Arcsin Function

For a final example, we quickly find the derivative of $y = \sin^{-1} x = \arcsin x$.

As usual, we simplify the equation by taking the sine of both sides:

$$
y = \sin^{-1} x \;\Longrightarrow\; \sin y = x.
$$

We next take the derivative of both sides of the equation and solve for $y' = \dfrac{dy}{dx}$:

$$
\sin y = x \;\Longrightarrow\; (\cos y) \cdot y' = 1 \;\Longrightarrow\; y' = \frac{1}{\cos y}.
$$

We want to rewrite this in terms of $x = \sin y$. Luckily, there is a simple trigonometric identity relating $\cos y$ to $\sin y$. We can solve it for $\cos y$ and "plug in":

$$
\cos^2 y + \sin^2 y = 1 \;\Longrightarrow\; \cos^2 y = 1 - \sin^2 y \;\Longrightarrow\; \cos y = \sqrt{1 - \sin^2 y}
$$

(Recall that $\cos y > 0$ on the range of $y = \sin^{-1} x$.) Plugging this into our equation for $y' = \dfrac{d}{dx}\sin^{-1} x$, we get:

$$
y' = \frac{1}{\cos y} = \frac{1}{\sqrt{1 - \sin^2 y}} = \frac{1}{\sqrt{1 - x^2}}.
$$

Notice that we made a choice between a positive and a negative square root when solving for $\cos y$. We chose the positive square root because we usually define $\sin^{-1} x$ to have outputs between $-\pi/2$ and $\pi/2$, and the cosine function is always positive on this interval.

When dealing with inverse functions we are often faced with choices like this; when in doubt, draw a graph and make sure your choices make sense in the context of your problem.
