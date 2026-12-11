# Proof of the Fundamental Theorem of Calculus

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Proof of the Second Fundamental Theorem of Calculus

**Theorem** (The Second Fundamental Theorem of Calculus): If $f$ is continuous and $F(x) = \displaystyle\int_a^x f(t)\,dt$, then $F'(x) = f(x)$.

**Proof**: Here we use the interpretation that $F(x)$ (formerly known as $G(x)$) equals the area under the curve between $a$ and $x$. Our goal is to take the derivative of $F$ and discover that it's equal to $f$.

> Figure 1: Graph of $f(x)$, with the shaded area $F(x)$ (from $a$ to $x$); there is also a thin region from $x$ to $x + \Delta x$.

We graph the equation $y = f(x)$ and keep track of where $a$, $x$ and $x + \Delta x$ are. This splits the area under the curve into pieces. The first piece is the area under the curve between $a$ and $x$ which is, by definition, $F(x)$. The second piece is a thin region; its area is $\Delta F$, which is the change in the area under the curve as $x$ increases by $\Delta x$.

We now approximate this thin region with area $\Delta F$ by a rectangle. Its base has width $\Delta x$ and its height is close to $f(x)$ (because $f$ is continuous). So

$$
\Delta F \approx \Delta x\,f(x).
$$

Divide both sides by $\Delta x$ to get $\dfrac{\Delta F}{\Delta x} \approx f(x)$, then take the limit as $\Delta x$ goes to zero to get the derivative:

$$
F'(x) = \lim_{\Delta x \to 0} \frac{\Delta F}{\Delta x} = f(x).
$$

## Clip 2: Proof of the First Fundamental Theorem of Calculus

The first fundamental theorem says that the integral of the derivative is the function; or, more precisely, that it's the difference between two outputs of that function.

**Theorem** (First Fundamental Theorem of Calculus): If $f$ is continuous and $F' = f$, then $\displaystyle\int_a^b f(x)\,dx = F(b) - F(a)$.

**Proof**: By using Riemann sums, we will define an antiderivative $G$ of $f$ and then use $G(x)$ to calculate $F(b) - F(a)$.

We start with the fact that $F' = f$ and $f$ is continuous. (It's not strictly necessary for $f$ to be continuous, but without this assumption we can't use the second fundamental theorem in our proof.)

Next, we define $G(x) = \displaystyle\int_a^x f(t)\,dt$. (We know that this function exists because we can define it using Riemann sums.)

The second fundamental theorem of calculus tells us that:

$$
G'(x) = f(x).
$$

So $F'(x) = G'(x)$. Therefore,

$$
(F - G)' = F' - G' = f - f = 0.
$$

Earlier, we used the mean value theorem to show that if two functions have the same derivative then they differ only by a constant, so $F - G$ is a constant; in other words,

$$
F(x) = G(x) + c.
$$

This is an essential step in an essential proof; all of calculus is founded on the fact that if two functions have the same derivative, they differ by a constant.

Now we compute $F(b) - F(a)$ to see that it is equal to the definite integral:

$$
\begin{aligned}
F(b) - F(a) &= (G(b) + c) - (G(a) + c) = G(b) - G(a) \\
&= \int_a^b f(t)\,dt - \int_a^a f(t)\,dt = \int_a^b f(t)\,dt - 0 = \int_a^b f(x)\,dx.
\end{aligned}
$$
