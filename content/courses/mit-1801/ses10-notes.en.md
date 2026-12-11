# Quotient Rule

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Quotient Rule

Now that we know the product rule we can find the derivatives of many more functions than we used to be able to. Our next step toward “differentiating everything” will be to learn a formula for differentiating quotients (fractions). The rule is

$$
\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2}.
$$

Why is this true? The definition of the derivative tells us that

$$
\left(\frac{u}{v}\right)' = \lim_{\Delta x \to 0} \frac{\dfrac{u(x + \Delta x)}{v(x + \Delta x)} - \dfrac{u(x)}{v(x)}}{\Delta x}.
$$

This is an unwieldy expression. We'll start to make sense of it by simplifying the numerator and by creating two new variables $\Delta u = u(x + \Delta x) - u(x)$ and $\Delta v = v(x + \Delta x) - v(x)$:

$$
\begin{aligned}
\frac{u(x + \Delta x)}{v(x + \Delta x)} - \frac{u(x)}{v(x)} &= \frac{u + \Delta u}{v + \Delta v} - \frac{u}{v} && (\text{since } u(x + \Delta x) = u(x) + \Delta u) \\
&= \frac{(u + \Delta u)v - u(v + \Delta v)}{(v + \Delta v)v} && (\text{common denominator}) \\
&= \frac{uv + (\Delta u)v - uv - u(\Delta v)}{(v + \Delta v)v} && (\text{expand}) \\
&= \frac{(\Delta u)v - u(\Delta v)}{(v + \Delta v)v} && (\text{since } uv - uv = 0).
\end{aligned}
$$

(*Translator's note: In the original text the third line prints $-u(\Delta v)$ as $+u(\Delta v)$; the translation corrects this.*)

Now that we've simplified the numerator, we can use it to simplify the difference quotient:

$$
\frac{\dfrac{u(x + \Delta x)}{v(x + \Delta x)} - \dfrac{u(x)}{v(x)}}{\Delta x} = \frac{1}{\Delta x} \cdot \frac{(\Delta u)v - u(\Delta v)}{(v + \Delta v)v} = \frac{\left(\dfrac{\Delta u}{\Delta x}\right)v - u\left(\dfrac{\Delta v}{\Delta x}\right)}{(v + \Delta v)v}.
$$

We're assuming that $v$ is differentiable and therefore continuous, so $\displaystyle\lim_{\Delta x \to 0} v(x + \Delta x) = v(x)$, i.e. $\Delta v \to 0$. Hence, by the definition of the derivative, as $\Delta x \to 0$,

$$
\frac{\left(\dfrac{\Delta u}{\Delta x}\right)v - u\left(\dfrac{\Delta v}{\Delta x}\right)}{(v + \Delta v)v} \longrightarrow \frac{\left(\dfrac{du}{dx}\right)v - u\left(\dfrac{dv}{dx}\right)}{v^2}.
$$

We conclude that

$$
\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2}.
$$

## Clip 2: Example: Reciprocals

Let's use the quotient rule in a simple example. The quotient rule tells us that

$$
\frac{d}{dx}\left(\frac{u}{v}\right) = \frac{\dfrac{du}{dx}v - u\dfrac{dv}{dx}}{v^2}.
$$

In this example $u = 1$, so we'll be finding the derivative of $\dfrac1v$, the reciprocal of $v$:

$$
\frac{d}{dx}\left(\frac1v\right) = \;?
$$

We're going to use the formula above. We know $u = 1$ and $v = v$, so we still need to find $\dfrac{du}{dx}$ and $\dfrac{dv}{dx}$ before we can apply the formula.

The derivative of a constant (like 1) is zero, so $\dfrac{du}{dx} = 0$. We don't know what $v$ is, so we'll just write $\dfrac{dv}{dx} = v'$. Plugging all this into the quotient rule formula, we get

$$
\frac{d}{dx}\left(\frac1v\right) = \frac{0 \cdot v - 1 \cdot v'}{v^2} = \frac{-v'}{v^2} = -v^{-2}v'.
$$

Now we have a general formula that lets us differentiate reciprocals! Next, let's use this formula to see what happens when $u = 1$ and $v = x^n$. Here again $\dfrac{du}{dx} = 0$, while $v' = \dfrac{d}{dx}x^n = nx^{n-1}$:

$$
\frac{d}{dx}\left(\frac{1}{x^n}\right) = -v^{-2}v' = -(x^n)^{-2}(nx^{n-1}) = -x^{-2n}(nx^{n-1}) = -nx^{-n-1}.
$$

But $\dfrac{1}{x^n} = x^{-n}$, which is $x$ to a power. We have a rule for taking the derivative of $x$ to a positive integer power; how does that compare to our new rule for the negative integer powers?

$$
\frac{d}{dx}x^{-n} = -nx^{-n-1}.
$$

This agrees with the formula $\dfrac{d}{dx}x^n = nx^{n-1}$, so the quotient rule confirms that our rule for taking the derivative of $x^n$ works even when $n$ is negative.
