# Constructing New Functions with the Second Fundamental Theorem

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: The Bell Curve

Our last example of a definite integral is

$$
F(x) = \int_0^x e^{-t^2}\,dt.
$$

As we've already remarked, this is a new function that we can't express in terms of functions we already know. To begin to understand the properties of this function $F$ we'll sketch its graph.

> Figure 1: The area under $e^{-t^2}$ from 0 to $x$ is $F(x)$.

The fundamental theorem tells us right away that:

$$
F'(x) = e^{-x^2}.
$$

It's easy to find the value of $F(0)$, because the “starting place” of the integral is 0:

$$
F(0) = \int_0^0 e^{-t^2}\,dt = 0.
$$

We can also compute the second derivative:

$$
F''(x) = -2xe^{-x^2}.
$$

The first derivative is always positive, so $F(x)$ is always increasing. Because the sign of $-2xe^{-x^2}$ is just the sign of $-2x$, its graph will be concave down when $x > 0$ and concave up when $x < 0$. And finally, $F'(0) = e^{-0} = 1$. (We often define functions so that their graphs have slope 1 in convenient locations.)

By combining all this information we get a pretty good idea of what the graph of the function looks like, even though we cannot write down a strictly algebraic equation for $F(x)$.

We want to know as much as possible about this function, so we'll discuss a few more features before moving on.

First we show that $F(x)$ is odd. As shown in Figure 1, $F(x)$ is the area under the graph of $e^{-t^2}$ between 0 and $x$. From the symmetry of the graph we see:

$$
\int_{-x}^0 e^{-t^2}\,dt = \int_0^x e^{-t^2}\,dt,
$$

so:

$$
F(-x) = \int_0^{-x} e^{-t^2}\,dt = -\int_{-x}^0 e^{-t^2}\,dt = -\int_0^x e^{-t^2}\,dt = -F(x).
$$

> Figure 2: The graph of $F(x) = \displaystyle\int_0^x e^{-t^2}\,dt$: an S-shaped curve passing through the origin with slope 1, approaching horizontal asymptotes at both ends.

We conclude that $F(x)$ is an odd function.

Because $F$ is odd we know that the part of its graph to the right of the $y$-axis is exactly a rotation of the part to the left. If we know the shape of one branch we immediately know the shape of the other branch.

Our final step to understanding the graph is to figure out what happens at the ends. It turns out that the graph approaches a horizontal asymptote as $x$ approaches positive infinity and, by symmetry, as $x$ goes to negative infinity. On the right, the graph rises to a certain level; on the left it falls to the negative of that level.

What is that level? It's the area under the graph of $e^{-t^2}$ between 0 and infinity: $\dfrac{\sqrt\pi}{2}$. It took several years for mathematicians to discover the exact value of this area.

$$
\lim_{x \to \infty} F(x) = \frac{\sqrt\pi}{2}, \qquad \lim_{x \to -\infty} F(x) = -\frac{\sqrt\pi}{2}.
$$

Because 1 is a nicer number to work with than $\frac{\sqrt\pi}{2}$, people define the **error function** to be:

$$
\operatorname{erf}(x) = \frac{2}{\sqrt\pi}\int_0^x e^{-t^2}\,dt = \frac{2}{\sqrt\pi}F(x).
$$

This is a famous function, as is its cousin, the standard normal distribution.

## Clip 2: More New Functions from Old

Using definite integrals, we can define many transcendental, or “new”, functions which cannot be expressed in elementary terms.

**Example: Fresnel Integrals**

$$
C(x) = \int_0^x \cos(t^2)\,dt, \qquad S(x) = \int_0^x \sin(t^2)\,dt.
$$

These are named after Augustin-Jean Fresnel and are used in optics.

**Example: A Function from Fourier Analysis**

$$
H(x) = \int_0^x \frac{\sin t}{t}\,dt.
$$

**Example: The Logarithmic Integral**

$$
\operatorname{Li}(x) = \int_2^x \frac{dt}{\ln t}.
$$

This function is significant because it is approximately equal to the number of primes less than $x$. If you can describe precisely how close the value of $\operatorname{Li}(x)$ is to the exact number of primes less than $x$ you'll have proven the **Riemann hypothesis**—a task mathematicians have been working on for over a century.

**Question**: Are we supposed to understand this stuff?

**Answer**: That's a good question. We're going to see a lot more of the function $F(x) = \displaystyle\int_0^x e^{-t^2}\,dt$ because it's associated with the normal distribution. The functions described in this segment are simply examples of other transcendental functions that are important and described by definite integrals. For this class, the only thing that you'll need to do with such functions are things like understanding the derivative, the second derivative, and sketching their graphs.
