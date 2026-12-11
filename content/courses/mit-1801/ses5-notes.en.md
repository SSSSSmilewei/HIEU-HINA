# Discontinuity

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Jump Discontinuities

A jump discontinuity occurs when the right-hand and left-hand limits exist but are not equal. We've already seen one example of a function with a jump discontinuity:

$$
f(x) = \begin{cases} x + 1 & x > 0 \\ -x & x \le 0 \end{cases}
$$

> Figure 1: Graph of the discontinuous function listed below (the same figure as in the previous session).

(*Translator's note: in the original text the condition on the second line is printed as $x \ge 0$; it should be $x \le 0$, and the translation corrects this.*)

For this function,

$$
\lim_{x \to 0^+} f(x) = 1,
$$

but $f(0) = 0$. (One can also say, $f$ is continuous from the left at 0, but not from the right.)

> Figure 2: Another example of a jump discontinuity: at $x_0$, $\displaystyle\lim_{x \to x_0^+}$ exists and $\displaystyle\lim_{x \to x_0^-}$ also exists, but the two are **not** equal — the graph “jumps” at $x_0$.

## Clip 2: Removable Discontinuities

At a **removable discontinuity**, the left-hand and right-hand limits are equal but either the function is not defined or not equal to these limits:

$$
\lim_{x \to x_0^+} f(x) = \lim_{x \to x_0^-} f(x) \ne f(x_0).
$$

> Figure 1: A removable discontinuity: the function is continuous everywhere except at one point (there is a “hole” in the graph).

For example, $g(x) = \dfrac{\sin x}{x}$ and $h(x) = \dfrac{1 - \cos x}{x}$ are defined for $x \ne 0$, but both functions have removable discontinuities. This is not obvious at all, but we will learn later that

$$
\lim_{x \to 0} \frac{\sin x}{x} = 1 \qquad\text{and}\qquad \lim_{x \to 0} \frac{1 - \cos x}{x} = 0.
$$

So both of these functions have removable discontinuities at $x = 0$ despite the fact that the fractions defining them have a denominator of 0 when $x = 0$.

## Clip 3: Infinite Discontinuities

In an **infinite discontinuity**, the left- and right-hand limits are infinite; they may be both positive, both negative, or one positive and one negative.

> Figure 1: An example of an infinite discontinuity: the graph of $y = \dfrac1x$.

From Figure 1, we see that $\displaystyle\lim_{x \to 0^+} \frac1x = \infty$ and $\displaystyle\lim_{x \to 0^-} \frac1x = -\infty$. Saying that a limit is $\infty$ is different from saying that the limit doesn't exist — the values of $\dfrac1x$ are changing in a very definite way as $x$ approaches 0 from either side. (Note that it's not true that $\displaystyle\lim_{x \to 0} \frac1x = \infty$ because $\infty$ and $-\infty$ are different.)

There are two more things we can learn from this example. First, sketch the graph of $\dfrac{d}{dx}\dfrac1x = -\dfrac{1}{x^2}$; it also has an infinite discontinuity at $x = 0$. Notice that the derivative of the function $\dfrac1x$ is always negative. It may seem strange to you that $\dfrac1x$ is increasing as $x$ approaches 0 from the positive side while the derivative is decreasing, but very often the graph of the derivative will look nothing like the graph of the original function.

What the graph of the derivative $-\dfrac{1}{x^2}$ is showing you is the slope of the graph of $\dfrac1x$. Where the graph of $\dfrac1x$ is not very steep, the graph of $-\dfrac{1}{x^2}$ lies close to the $x$-axis. Where the graph of $\dfrac1x$ is steep, the graph of $-\dfrac{1}{x^2}$ is far away from the $x$-axis. The value of $-\dfrac{1}{x^2}$ is always negative, and the graph of $\dfrac1x$ always slopes downward.

Finally, $\dfrac1x$ is an odd function and $-\dfrac{1}{x^2}$ is an even function. When you take the derivative of an odd function you always get an even function, and vice-versa. If you can easily identify odd and even functions, this is a good way to check your work.

> Figure 2: Top: graph of $f(x) = \dfrac1x$; bottom: graph of $f'(x) = -\dfrac{1}{x^2}$ (the two branches below the $x$-axis, tending down to $-\infty$ near 0).

## Clip 4: Other (Ugly) Discontinuities

The limit $\displaystyle\lim_{x \to 0} \sin(1/x)$ is undefined as $x$ goes to 0. The graph of $y = \sin(1/x)$ oscillates more and more wildly as it gets closer to the origin; the function $\sin(1/x)$ has no left or right limit as $x$ goes to 0. Here, we say the limit **does not exist**.

> Figure 1: An example of an ugly discontinuity: a function that oscillates a lot as it approaches the origin.

There are many discontinuities of this type — for example, things that oscillate as time goes to infinity — but we're not going to worry about them in this course.

## Clip 5: Differentiable Implies Continuous

**Theorem**: If $f$ is differentiable at $x_0$, then $f$ is continuous at $x_0$.

We need to prove this theorem so that we can use it to find general formulas for products and quotients of functions.

We begin by writing down what we need to prove; we choose this carefully to make the rest of the proof easier. We want to show that

$$
\lim_{x \to x_0} \bigl(f(x) - f(x_0)\bigr) = 0.
$$

This is the same as saying that the function is continuous, because to prove that a function is continuous, we show that $\displaystyle\lim_{x \to x_0} f(x) = f(x_0)$.

We prove $\displaystyle\lim_{x \to x_0} \bigl(f(x) - f(x_0)\bigr) = 0$ by multiplying and dividing it by the same number — this won't change its value:

$$
\lim_{x \to x_0} \bigl(f(x) - f(x_0)\bigr) = \lim_{x \to x_0} \frac{f(x) - f(x_0)}{x - x_0}(x - x_0) = f'(x_0) \cdot 0 = 0.
$$

(Notice that we used our assumption that $f$ was differentiable when we wrote down $f'(x_0)$.)

But wait! When we multiplied and divided by $x - x_0$, weren't we multiplying and dividing by zero? We know from our algebra classes that this never works! It turns out that we're safe because we're using limits. Although $x$ gets closer and closer to $x_0$, it never actually equals $x_0$, and so we never quite divide by 0. That's what limits are for; $x - x_0$ may be small, but it's always non-zero.

So this calculation is valid, it's true that $\displaystyle\lim_{x \to x_0} \bigl(f(x) - f(x_0)\bigr) = 0$, and it's true that differentiable functions are continuous.
