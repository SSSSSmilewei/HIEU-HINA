# Worked Example: The Path of a Falling Body

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

A boy on a roof throws a ball. Suppose the horizontal coordinate of the ball is $x(t) = t$ meters, and the vertical coordinate satisfies the following conditions:

$$
y''(t) = -9.8 \text{ m/s}^2, \qquad y'(0) = 0, \qquad y(0) = 5 \text{ m}.
$$

a) Find, in terms of $t$ alone, an equation for $y$.

b) Find the parametrization $(x(t), y(t))$ describing the path of the ball.

c) Find the speed $\dfrac{ds}{dt}$ of the ball (this answer is valid only until the ball hits the ground).

<details>
<summary>Solution</summary>

It may help to draw a picture first. The boy stands at the vertex of the ball's path, which turns out to be a parabola. The ball moves forward at a constant rate of 1 meter per second; its height decreases slowly at first, then faster and faster.

**a)** Here we are given the second derivative of a function together with some initial conditions, and asked for an equation for the function. Roughly speaking, we find the antiderivative $F(t) + c$ and then use the initial conditions to solve for $c$. In detail:

$$
\begin{aligned}
y''(t) &= -9.8, \\
y'(t) &= -9.8t + c, \\
y'(0) &= -9.8 \cdot 0 + c, \\
y'(0) = 0 &\;\Longrightarrow\; c = 0, \\
y'(t) &= -9.8t.
\end{aligned}
$$

$$
\begin{aligned}
y'(t) &= -9.8t, \\
y(t) &= -\frac12 \cdot 9.8t^2 + C = -4.9t^2 + C, \\
y(0) = 5 &\;\Longrightarrow\; C = 5, \\
y(t) &= 5 - 4.9t^2.
\end{aligned}
$$

**b)** With part (a) done, this part is easy. Breaking such a problem into its $x$ and $y$ components makes it easier to handle.

We are given $x(t) = t$, and we found $y(t) = 5 - 4.9t^2$, so

$$
(x(t), y(t)) = (t, 5 - 4.9t^2).
$$

You can graph this curve to see whether the answer is reasonable.

**c)** In general,

$$
\frac{ds}{dt} = \sqrt{\left(\frac{dx}{dt}\right)^2 + \left(\frac{dy}{dt}\right)^2}.
$$

Here $\dfrac{dx}{dt} = x'(t) = 1$ and $\dfrac{dy}{dt} = y' = -9.8t$. Therefore

$$
\frac{ds}{dt} = \sqrt{1^2 + (-9.8t)^2} \approx \sqrt{1 + 96t^2}.
$$

The ball's speed starts at 1 meter per second and increases with $t$. After about a second, the ball is moving at about 10 meters per second. This seems reasonable. (For comparison, a ball thrown by a baseball pitcher moves at about 40 meters per second.)

If you want more practice with parametric equations, compute the time and place where the ball lands ($y(t) = 0$), and its speed at that moment. (Answer added by this site: $t = \sqrt{5/4.9} \approx 1.01$ seconds, landing at $x \approx 1.01$ meters, with speed about $\sqrt{1 + 96 \cdot 1.02} \approx 9.95$ meters per second.)

(*Translator's note: the original solution drops the negative sign in $y''(t) = -9.8$, writing $y''(t) = 9.8$, and gets $y(t) = 4.9t^2 + 5$, in which case the ball would fly higher and higher. Under the conditions given in the problem, it should be $y(t) = 5 - 4.9t^2$; the translation has been corrected, and the speed computation is unaffected. The original also writes the units of the acceleration as “meters/second” and calls the “height” the “horizontal position”; both have been corrected here as well.*)

</details>
