# Integrals of sinⁿx cosᵐx: Odd Powers

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Review of Trigonometric Identities

The topic of this segment is the use of trigonometric substitutions in integration. We start by reviewing some basic facts about trigonometry.

> Figure 1: The unit circle; the point at angle $\theta$ is $(\cos\theta, \sin\theta)$.

Trigonometry is based on the circle of radius 1 centered at $(0, 0)$. A point on that circle at angle $\theta$ (see Figure 1) has coordinates $(\cos\theta, \sin\theta)$. Because the radius of the circle is 1, the Pythagorean theorem tells us right away that $\sin^2\theta + \cos^2\theta = 1$. (Remember that $\sin^2\theta$ means $(\sin\theta)^2$.) You may also remember some double angle formulas:

$$
\begin{aligned}
\sin^2\theta + \cos^2\theta &= 1, \\
\cos(2\theta) &= \cos^2\theta - \sin^2\theta, \\
\sin(2\theta) &= 2\sin\theta\cos\theta.
\end{aligned}
$$

From the double angle formula for $\cos(2\theta)$ we can derive the half angle formula:

$$
\cos(2\theta) = \cos^2\theta - \sin^2\theta = \cos^2\theta - (1 - \cos^2\theta) = 2\cos^2\theta - 1 \;\Longrightarrow\; \cos^2\theta = \frac{1 + \cos(2\theta)}{2}.
$$

This formula will allow us to rewrite powers like $\cos^2\theta$ in lower degree terms. A similar calculation shows that:

$$
\sin^2\theta = \frac{1 - \cos(2\theta)}{2}.
$$

## Clip 2: Integral of sinn(x) cos(x)

You already know something about integrating trigonometric functions; you can reverse anything you know about the derivative of a trigonometric function to get a fact about antiderivatives:

$$
d\sin x = \cos x\,dx \;\Longrightarrow\; \int \cos x\,dx = \sin x + c,
$$

$$
d\cos x = -\sin x\,dx \;\Longrightarrow\; \int \sin x\,dx = -\cos x + c.
$$

Our plan is to use these two integration formulas and a few trig identities to derive more complicated formulas involving trig functions.

Our first topic is integrals of the form:

$$
\int \sin^n x\cos^m x\,dx
$$

where $m$ and $n$ are non-negative integers. Integrals like this appear in Fourier series, among other places.

There are two cases to think about here. The easy case is the one in which at least one exponent is odd.

**Example**: $m = 1$.

The trick in calculating $\displaystyle\int \sin^n(x)\cos(x)\,dx$ is to make the substitution $u = \sin x$, so $du = \cos x\,dx$:

$$
\int \sin^n(x)\cos(x)\,dx = \int u^n\,du = \frac{u^{n+1}}{n + 1} + c = \frac{\sin^{n+1}x}{n + 1} + c.
$$

Although the answer $\dfrac{u^{n+1}}{n + 1} + c$ looks nice, you need to reverse your substitution and plug in $\sin x$ for $u$ at the end, because while you may know what $u$ is, your grader or employer does not.

What made this problem easy is that $\cos x$ is the derivative of $\sin x$.

## Clip 3: Integral of sin3(x) cos2(x)

One of the exponents is odd, so this is the easy case, though not as easy as the previous example. We use the trig identity $\sin^2x + \cos^2x = 1$ to remove the largest even power in the term with the odd exponent, turning this integral into one in which the odd exponent is 1.

In this case the odd exponent is on $\sin x$, so we use:

$$
\sin^2x = 1 - \cos^2x.
$$

$$
\int \sin^3x\cos^2x\,dx = \int (\sin^2x \cdot \sin x)\cos^2x\,dx = \int (1 - \cos^2x) \cdot \sin x\cos^2x\,dx = \int (\cos^2x - \cos^4x)\sin x\,dx.
$$

This is now very similar to our previous example. We use the substitution:

$$
u = \cos x, \qquad du = -\sin x\,dx,
$$

To get:

$$
\int \sin^3x\cos^2x\,dx = \int (u^2 - u^4) \cdot (-du) = -\frac{u^3}{3} + \frac{u^5}{5} + c = -\frac{\cos^3x}{3} + \frac{\cos^5x}{5} + c.
$$

(*Translator's note: In the original text, this line is misprinted as $(u^2 - u^4x)$ and $\dfrac{u^6}{5}$; the result on the last line is correct, and the translation has been corrected.*)

At this point it's a good idea to check your work by differentiating your answer and then applying trig identities to see that the result equals the original integrand.

## Clip 4: Integral of sin3(x)

The integral $\displaystyle\int \sin^3x\,dx$ is of the form $\displaystyle\int \sin^nx\cos^mx\,dx$ with one exponent odd and the other exponent equal to zero, so it is in the easy case. We again use the trig identity $\sin^2x + \cos^2x = 1$ to remove the largest power of $\sin x$ that we can from the cube:

$$
\int \sin^3x\,dx = \int (1 - \cos^2x)\sin x\,dx.
$$

Substitute $u = \cos x$ and $du = -\sin x\,dx$ to get:

$$
\int \sin^3x\,dx = \int (1 - u^2)(-du) = -u + \frac{u^3}{3} + c = -\cos x + \frac{\cos^3x}{3} + c.
$$

In general, any time you have an odd power in an integral of the form $\displaystyle\int \sin^nx\cos^mx\,dx$ you can integrate it using the trig identity $\sin^2x + \cos^2x = 1$ and a substitution.
