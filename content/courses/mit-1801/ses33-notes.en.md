# Newton's Method

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Newton&rsquo;s Method

**Newton's method** is a powerful tool for solving equations of the form $f(x) = 0$.

**Example**: Solve $x^2 = 5$.

We're going to use Newton's method to find a numerical approximation for $\sqrt5$. Any equation that you understand can be solved this way. In order to use Newton's method, we define $f(x) = x^2 - 5$. By finding the value of $x$ for which $f(x) = 0$ we solve the equation $x^2 = 5$.

Our goal is to discover where the graph crosses the $x$-axis. We start with an initial guess — we'll guess $x_0 = 2$, since $\sqrt5 \approx \sqrt4 = 2$. This is not a very good guess; $f(2) = -1$, and we're looking for a number $x$ for which $f(x) = 0$. We'll try to improve our guess.

We pretend that the function is linear, and look for the point where the tangent line to the function at $x_0$ crosses the $x$-axis: see Figure 1. This point $(x_1, 0)$ gives us a new guess at our solution: $x_1$.

> Figure 1: Illustration of Newton's method: draw the tangent line at $x_0$; it crosses the $x$-axis at $x_1$. Draw the tangent line at $x_1$; it crosses at $x_2$... The iterates get closer and closer to the point where the curve crosses the $x$-axis.

The equation for the tangent line is:

$$
y - y_0 = m(x - x_0).
$$

Where the tangent line intercepts the $x$-axis, $y = 0$, and the x-coordinate of that point is our new guess $x_1$:

$$
-y_0 = m(x_1 - x_0) \;\Longrightarrow\; -\frac{y_0}{m} = x_1 - x_0 \;\Longrightarrow\; x_1 = x_0 - \frac{y_0}{m}.
$$

In terms of $f$:

$$
y_0 = f(x_0), \qquad m = f'(x_0),
$$

because $m$ is the slope of the tangent line to $y = f(x)$ at the point $(x_0, y_0)$. Therefore,

$$
x_1 = x_0 - \frac{f(x_0)}{f'(x_0)}.
$$

The point of Newton's method is that we can improve our new guess by repeating this process. To get our $n + 1$st guess we apply this formula to our $n$th guess:

$$
x_{n+1} = x_n - \frac{f(x_n)}{f'(x_n)}.
$$

In our example, $x_0 = 2$ and $f(x) = x^2 - 5$. We first calculate $f'(x) = 2x$. Thus,

$$
x_1 = x_0 - \frac{x_0^2 - 5}{2x_0} = x_0 - \frac12x_0 + \frac{5}{2x_0} = \frac12x_0 + \frac{5}{2x_0}.
$$

The main idea is to repeat (iterate) this process:

$$
x_2 = \frac12x_1 + \frac{5}{2x_1}, \qquad x_3 = \frac12x_2 + \frac{5}{2x_2},
$$

and so on. The procedure approximates $\sqrt5$ extremely well.

Let's see how well this works:

$$
\begin{aligned}
x_1 &= \frac12 \cdot 2 + \frac{5}{2 \cdot 2} = 1 + \frac54 = \frac94, \\
x_2 &= \frac12 \cdot \frac94 + \frac52 \cdot \frac49 = \frac98 + \frac{10}{9} = \frac{161}{72}, \\
x_3 &= \frac12 \cdot \frac{161}{72} + \frac52 \cdot \frac{72}{161}.
\end{aligned}
$$

| $n$ | $x_n$ | size of $\sqrt5 - x_n$ |
|---|---|---|
| 0 | 2 | $2 \times 10^{-1}$ |
| 1 | $\dfrac94$ | $10^{-2}$ |
| 2 | $\dfrac{161}{72}$ | $4 \times 10^{-5}$ |
| 3 | $\dfrac12 \cdot \dfrac{161}{72} + \dfrac52 \cdot \dfrac{72}{161}$ | $10^{-10}$ |

Notice that the number of digits of accuracy doubles with each iteration; $x_2$ is as good an approximation as you'll ever need, and $x_3$ is as good an approximation as the one displayed by your calculator.

## Clip 2: Newton&rsquo;s Method, Continued

Today we'll discuss the accuracy of Newton's Method.

Recall how Newton's method works: to find the point at which a graph crosses the $x$-axis you make an initial guess $x_0$ at the x-coordinate of that crossing. You then find the tangent line to the graph at $x_0$ and use it to improve your guess: $x_1$ is the x-coordinate at which the tangent line crosses the $x$-axis. (See Figure 1.) You can now draw the tangent line at $x_1$ to get a new guess $x_2$, and so on.

> Figure 1: Illustration of Newton's method (same as above).

In algebraic terms,

$$
x_1 = x_0 - \frac{f(x_0)}{f'(x_0)}, \qquad x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}.
$$

Figure 2 illustrates the $k$th iteration of Newton's method.

If we're going to use this to get numerical approximations of solutions, we should know how accurate it is. If $x$ is the exact value of the solution, then $x_1$ is $E_1 = |x - x_1|$ away from the exact answer. The **error** in our approximation at step $n$ is $E_n = |x - x_n|$.

Last time we saw that error values of $E_n = |\sqrt5 - x_n|$ quickly became very close to zero. It turns out that $E_2 \sim E_1^2$ (in general, $E_{n+1} \sim E_n^2$). So if $E_0 = 10^{-1}$, the size of the error can be expected to decrease as follows:

| $E_0$ | $E_1$ | $E_2$ | $E_3$ | $E_4$ |
|---|---|---|---|---|
| $10^{-1}$ | $10^{-2}$ | $10^{-4}$ | $10^{-8}$ | $10^{-16}$ |

The number of digits of accuracy doubles at each step!

> Figure 2: The $k$th iteration of Newton's method: the tangent line at the point $(x_k, y_k)$ on the curve $y = f(x)$ crosses the $x$-axis at $x_{k+1}$.

Newton's method works (very) well if $|f'|$ is not too small, $|f''|$ is not too big, and $x_0$ starts near the solution $x$.

## Clip 3: Newton&rsquo;s Method: What Could Go Wrong?

Newton's method works (very) well if $|f'|$ is not too small, $|f''|$ is not too big, and $x_0$ starts near the solution $x$.

We're not going to discuss these conditions in detail, but let's see why they're there. If $f''$ is too large the graph would be sharply curved, in which case the tangent line might not be a good approximation to the graph and $x_1$ might not be close to the solution. There are a couple of things that can go wrong if $x_0$ is too far from the solution, which we'll discuss now.

If the error $E_0 = |x - x_0|$ is greater than 1 and $E_1 \sim E_0^2$, the error of your estimate could actually increase as you apply Newton's method.

In the example $f(x) = x^2 - 5$, if we had chosen $x_0 = -2$ we would have found the solution $-\sqrt5$ and not $\sqrt5$. This convergence to an unexpected root is illustrated in Figure 1.

> Figure 1: Newton's method converging to an unexpected root: the tangent line drawn at $x_0$ on the left half of the parabola $y = x^2 - 5$ gives an $x_1$ on the left, and the iteration heads toward the negative root.

(*Translator's note: the original figure labels the curve $y = x^2 - 3$; according to the text it should be $y = x^2 - 5$, and the translation corrects this.*)

In the same example, if we chose $x_0 = 0$ then $f'(x_0) = 0$ and $x_1 = x_0 - \dfrac{f(x_0)}{f'(x_0)}$ is undefined.

Finally, there's a chance that Newton's method will cycle back and forth between two values and never converge at all. This failure is illustrated in Figure 2: $x_2 = x_0$, $x_3 = x_1$, and so forth.

Newton's method is a good way of approximating solutions, but applying it requires some intelligence. You must beware of getting an unexpected result or no result at all. The better your initial guess at the solution, the more likely you are to get a correct result.

> Figure 2: Newton's method cycling between $x_0$ and $x_1$: the tangent line at $(x_0, y_0)$ crosses the $x$-axis at $x_1$, and the tangent line at $(x_1, y_1)$ crosses back at $x_0$.
