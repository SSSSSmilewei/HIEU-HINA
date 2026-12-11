# Trig Substitution

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Example of Trig Substitution

$$
\int \frac{dx}{x^2\sqrt{1 + x^2}} = ?
$$

This is an ugly integral. The square root is the ugliest part, so we'll try to rewrite it in such a way that we can get rid of the square. If we let $x = \tan\theta$, the identity $\sec^2\theta = 1 + \tan^2\theta$ will allow this. We'll then have $dx = \sec^2\theta\,d\theta$:

$$
\int \frac{dx}{x^2\sqrt{1 + x^2}} = \int \frac{\sec^2\theta\,d\theta}{\tan^2\theta\sqrt{1 + \tan^2\theta}} = \int \frac{\sec^2\theta\,d\theta}{\tan^2\theta\sqrt{\sec^2\theta}} = \int \frac{\sec^2\theta\,d\theta}{\tan^2\theta\sec\theta} = \int \frac{\sec\theta\,d\theta}{\tan^2\theta}.
$$

When faced with an assortment of different trig functions like this one, it's a good idea to rewrite everything in terms of $\sin\theta$ and $\cos\theta$:

$$
\int \frac{dx}{x^2\sqrt{1 + x^2}} = \int \frac{\frac{1}{\cos\theta}\,d\theta}{\frac{\sin^2\theta}{\cos^2\theta}} = \int \frac{\cos^2\theta\,d\theta}{\cos\theta\sin^2\theta} = \int \frac{\cos\theta\,d\theta}{\sin^2\theta}.
$$

The ugliest part of this integral is the $\sin^2\theta$ in the denominator. Since $\cos\theta\,d\theta$ is the derivative of $\sin\theta$, we make the substitution $u = \sin\theta$, $du = \cos\theta\,d\theta$:

$$
\int \frac{dx}{x^2\sqrt{1 + x^2}} = \int \frac{\cos\theta\,d\theta}{\sin^2\theta} = \int \frac{du}{u^2} = -\frac1u + c.
$$

Now we have to reverse our substitutions:

$$
\int \frac{dx}{x^2\sqrt{1 + x^2}} = -\frac{1}{\sin\theta} + c = -\csc\theta + c.
$$

It's not clear how to undo the substitution $x = \tan\theta$. Luckily there is a general method for undoing substitutions like this, which is to go back to thinking of trig functions as ratios of side lengths of a right triangle.

> Figure 1: Undoing the trig substitution: a right triangle with an angle $\theta$ whose opposite leg has length $x$ and whose adjacent leg has length 1.

We know $x = \tan\theta$, and we know that $\tan\theta$ equals the length of the leg opposite $\theta$ divided by the length of the adjacent leg. Figure 1 shows a right triangle with an angle $\theta$, an opposite leg of length $x$, and an adjacent leg of length 1. The Pythagorean theorem tells us that the hypotenuse must have length $\sqrt{1 + x^2}$. Now we can deduce that

$$
\csc\theta = \frac{\text{hypotenuse}}{\text{opposite side}} = \frac{\sqrt{1 + x^2}}{x}.
$$

Hence,

$$
\int \frac{dx}{x^2\sqrt{1 + x^2}} = -\frac{\sqrt{1 + x^2}}{x} + c.
$$

In the process of computing this integral we saw the following: trig substitution, rewriting trig functions in terms of sine and cosine, direct substitution, and undoing trig substitution.

What actually happened when we undid that trig substitution was that we computed $\csc(\arctan(x))$. In other words, we composed a trig function with the inverse of another trig function.

## Clip 2: Undoing Trig Substitution

Professor Miller plays a game in which students give him a trig function and an inverse trig function, and then he tries to compute their composition. As we've seen, this is sometimes the final step in integration by trig substitution.

$$
\underline{\quad}(\operatorname{arc}\underline{\quad}\,x) = ?
$$

**Example:** $\tan(\operatorname{arccsc}x) = ?$

**Question:** Isn't $\tan(\operatorname{arccsc}x)$ acceptable as a final answer?

**Answer:** What does "acceptable" mean? The expression $-\csc(\arctan x)$ was a correct final answer, but $-\dfrac{\sqrt{1 + x^2}}{x}$ is a nicer, more insightful, and probably more useful answer.

To simplify $\tan(\operatorname{arccsc}x)$ we draw a triangle illustrating an angle whose cosecant is $x$; see Figure 1. We know that

$$
x = \csc\theta = \frac{1}{\sin\theta} = \frac{\text{hypotenuse}}{\text{opposite side}},
$$

so we choose convenient values $x$ and 1 to be the lengths of the hypotenuse and the opposite side.

> Figure 1: $\theta = \operatorname{arccsc}x$, so $x = \csc\theta$: a right triangle with hypotenuse of length $x$, opposite leg of length 1 for the angle $\theta$, and adjacent leg of length $\sqrt{x^2 - 1}$.

Once we've drawn our triangle we can compute that the length of the adjacent side must be $\sqrt{x^2 - 1}$, and so

$$
\tan\theta = \frac{\text{opposite side}}{\text{adjacent side}} = \frac{1}{\sqrt{x^2 - 1}}.
$$

Since $x = \csc\theta$, we have:

$$
\tan(\operatorname{arccsc}x) = \tan\theta = \frac{1}{\sqrt{x^2 - 1}}.
$$

Whenever you have to undo a trig substitution, this technique is likely to be useful.

## Clip 3: Summary of Trig Substitution

Here is a table of different trig substitutions and how they can be useful.

| If your integrand contains | Make substitution | To get |
|---|---|---|
| $\sqrt{a^2 - x^2}$ | $x = a\cos\theta$ or $x = a\sin\theta$ | $a\sin\theta$ or $a\cos\theta$ |
| $\sqrt{a^2 + x^2}$ | $x = a\tan\theta$ | $a\sec\theta$ |
| $\sqrt{x^2 - a^2}$ | $x = a\sec\theta$ | $a\tan\theta$ |

These are the three basic forms which are integrated using trig substitution. In general, you use trig substitution to replace the square root of a quadratic function by a trigonometric function. Once you've done this, integrate, then use what we've learned about right triangles and undoing trig substitution to get a final answer.
