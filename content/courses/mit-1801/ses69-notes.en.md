# Integrals of sinⁿx cosᵐx: Even Powers

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Integral of cos2(x)

What if we have to integrate $\displaystyle\int \sin^nx\cos^mx\,dx$ when both exponents are even? This is a harder case; we'll use the half angle formulas to solve it.

$$
\cos^2\theta = \frac{1 + \cos(2\theta)}{2}, \qquad \sin^2\theta = \frac{1 - \cos(2\theta)}{2}.
$$

These formulas help us by turning even powers of $\sin x$ and $\cos x$ into (lower) powers of $\cos(2x)$.

If we wanted to integrate:

$$
\int \cos^2x\,dx,
$$

we could rewrite it as $\displaystyle\int (1 - \sin^2x)\,dx$, but the new integral is at least as hard as the one we started with. Instead we use a half angle formula:

$$
\int \cos^2x\,dx = \int \frac{1 + \cos(2x)}{2}\,dx = \frac x2 + \frac{\sin 2x}{4} + c.
$$

Notice that $\dfrac x2$ appears in the solution and is not a trigonometric function!

## Clip 2: Integral of sin2(x) cos2(x)

To integrate $\sin^2x\cos^2x$ we once again use the half angle formulas:

$$
\cos^2\theta = \frac{1 + \cos(2\theta)}{2}, \qquad \sin^2\theta = \frac{1 - \cos(2\theta)}{2}.
$$

It's a good idea to do your trigonometric and algebraic manipulations of the integrand off to the side on your paper, so that you don't have to continuously copy over (and maybe forget) the integral sign and the $dx$.

Side work:

$$
\sin^2x\cos^2x = \left(\frac{1 - \cos(2x)}{2}\right)\left(\frac{1 + \cos(2x)}{2}\right) = \frac{1 - \cos^2(2x)}{4}.
$$

We still have a square, so we're still not in the easy case. But this is an easier "hard" case, especially since we just computed $\displaystyle\int \cos^2x\,dx$. We could use that, but instead let's continue to use half angle formulas until we reach an easy case:

$$
\sin^2x\cos^2x = \frac{1 - \cos^2(2x)}{4} = \frac14 - \frac{1 + \cos(4x)}{4 \cdot 2} = \frac18 - \frac{\cos(4x)}{8}.
$$

Once we've done the side work we substitute back into the original integral to get:

$$
\int \sin^2x\cos^2x\,dx = \int \left(\frac18 - \frac{\cos(4x)}{8}\right)dx = \frac x8 - \frac{\sin(4x)}{8 \cdot 4} + c.
$$

We should now be able to calculate any integral of the form $\displaystyle\int \sin^nx\cos^mx\,dx$.

Using the identity

$$
\sin(2\theta) = 2\sin\theta\cos\theta
$$

here's an alternate way of doing the side work:

$$
\sin^2x\cos^2x = (\sin x\cos x)^2 = \left(\frac{\sin(2x)}{2}\right)^2 = \frac{\sin^2(2x)}{4} = \frac14\left(\frac{1 - \cos(4x)}{2}\right) = \frac18 - \frac{\cos(4x)}{8}.
$$

Using the double angle formula for the sine function reduces the number of factors of $\sin x$ and $\cos x$, but not quite far enough; it leaves us with a factor of $\sin^2(2x)$. Next, the half angle formula for the sine function allows us to reduce this to a constant minus a multiple of the cosine function.

Note that we get the same expression we did before.
