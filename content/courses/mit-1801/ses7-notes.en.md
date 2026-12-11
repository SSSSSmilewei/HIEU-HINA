# Derivatives of Sine and Cosine

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Derivative of sin(x), Algebraic Proof

A specific derivative formula tells us how to take the derivative of a specific function: if $f(x) = x^n$ then $f'(x) = nx^{n-1}$. We'll now compute a specific formula for the derivative of the function $\sin x$.

As before, we begin with the definition of the derivative:

$$
\frac{d}{dx}\sin x = \lim_{\Delta x \to 0} \frac{\sin(x + \Delta x) - \sin x}{\Delta x}.
$$

You may remember the following angle sum formula from high school:

$$
\sin(a + b) = \sin a \cos b + \sin b \cos a.
$$

This lets us untangle the $x$ from the $\Delta x$ as follows:

$$
\frac{d}{dx}\sin x = \lim_{\Delta x \to 0} \frac{\sin x \cos \Delta x + \cos x \sin \Delta x - \sin x}{\Delta x}.
$$

We can simplify this expression using some basic algebraic facts:

$$
\begin{aligned}
\frac{d}{dx}\sin x &= \lim_{\Delta x \to 0} \left[\frac{\sin x \cos \Delta x - \sin x}{\Delta x} + \frac{\cos x \sin \Delta x}{\Delta x}\right] \\
&= \lim_{\Delta x \to 0} \left[\frac{\sin x(\cos \Delta x - 1)}{\Delta x} + \frac{\cos x \sin \Delta x}{\Delta x}\right] \\
&= \lim_{\Delta x \to 0} \left[\sin x\left(\frac{\cos \Delta x - 1}{\Delta x}\right) + \cos x\left(\frac{\sin \Delta x}{\Delta x}\right)\right] \\
&= \lim_{\Delta x \to 0} \sin x\left(\frac{\cos \Delta x - 1}{\Delta x}\right) + \lim_{\Delta x \to 0} \cos x\left(\frac{\sin \Delta x}{\Delta x}\right).
\end{aligned}
$$

We now have two familiar functions — $\sin x$ and $\cos x$ — and two ugly looking fractions to deal with. The fractions may be familiar from our discussion of removable discontinuities:

$$
\lim_{\Delta x \to 0} \frac{\cos \Delta x - 1}{\Delta x} = 0, \qquad \lim_{\Delta x \to 0} \frac{\sin \Delta x}{\Delta x} = 1.
$$

Using these (as yet unproven) facts, the expression above simplifies to $\sin x \cdot 0 + \cos x \cdot 1 = \cos x$. We conclude:

$$
\frac{d}{dx}\sin x = \cos x.
$$

## Clip 2: Derivative of cos(x)

What is the specific formula for the derivative of the function $\cos x$?

This calculation is very similar to that of the derivative of $\sin x$. If you get stuck on a step here it may help to go back and review the corresponding step there.

As in the calculation of $\dfrac{d}{dx}\sin x$, we begin with the definition of the derivative:

$$
\frac{d}{dx}\cos x = \lim_{\Delta x \to 0} \frac{\cos(x + \Delta x) - \cos x}{\Delta x}.
$$

Use the angle sum formula $\cos(a + b) = \cos a \cos b - \sin a \sin b$ and then simplify:

$$
\begin{aligned}
\frac{d}{dx}\cos x &= \lim_{\Delta x \to 0} \frac{\cos x \cos \Delta x - \sin x \sin \Delta x - \cos x}{\Delta x} \\
&= \lim_{\Delta x \to 0} \left[\frac{\cos x(\cos \Delta x - 1)}{\Delta x} - \frac{\sin x \sin \Delta x}{\Delta x}\right] \\
&= \lim_{\Delta x \to 0} \cos x\left(\frac{\cos \Delta x - 1}{\Delta x}\right) + \lim_{\Delta x \to 0} (-\sin x)\left(\frac{\sin \Delta x}{\Delta x}\right).
\end{aligned}
$$

Once again we use the following (unproven) facts:

$$
\text{(A)}\quad \lim_{\Delta x \to 0} \frac{\cos \Delta x - 1}{\Delta x} = 0, \qquad \text{(B)}\quad \lim_{\Delta x \to 0} \frac{\sin \Delta x}{\Delta x} = 1.
$$

And we conclude:

$$
\frac{d}{dx}\cos x = \cos x \cdot 0 + (-\sin x) \cdot 1 = -\sin x.
$$
