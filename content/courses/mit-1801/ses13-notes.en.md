# Implicit Differentiation

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Implicit Differentiation

We've learned a few specific and several general formulas for finding derivatives. Today we'll use the chain rule to further expand our ability to differentiate functions. Today's topic is **implicit differentiation**, which will allow us to differentiate many functions we haven't been able to differentiate yet.

## Clip 2: Implicit Differentiation: Rational Exponent Rule

We know that if $n$ is an integer then the derivative of $y = x^n$ is $nx^{n-1}$. Does this formula still work if $n$ is not an integer? In other words,

$$
\frac{d}{dx}(x^a) = ax^{a-1}
$$

Is it true?

We proved this formula using the definition of the derivative and the binomial theorem for $a = 1, 2, \ldots$. From this, we also got the formula for $a = -1, -2, \ldots$. Now we'll extend this formula to cover rational numbers $a = \dfrac{m}{n}$ as well. In particular, this will let us take the derivative of $y = \sqrt[n]{x} = x^{1/n}$.

Suppose $y = x^{m/n}$, where $m$ and $n$ are integers. We want to compute $\dfrac{dy}{dx}$. None of the rules we've learned so far seem helpful here, and if we use the definition of the derivative we'll get stuck trying to simplify $(x + \Delta x)^{m/n}$. We need a new idea.

The thing that's keeping us from using the definition of the derivative is that the denominator of $n$ in the exponent forces us to take the $n$th root of $x$. We could solve this problem by raising both sides of the equation to the $n$th power:

$$
y = x^{m/n} \;\Longrightarrow\; y^n = \left(x^{m/n}\right)^n = x^{\frac mn \cdot n} = x^m.
$$

What happens if we try to take the derivative now by applying the operator $\dfrac{d}{dx}$? We have a rule for finding the derivative of a variable raised to an integer power; we can use this rule on both sides of the equation $y^n = x^m$:

$$
\frac{d}{dx}y^n = \frac{d}{dx}x^m.
$$

How do we compute $\dfrac{d}{dx}y^n$? We know that $y$ is a function of $x$, so we can apply the chain rule with outside function $y^n$ and inside function $y$. Suppose $u = y^n$; then the chain rule tells us

$$
\frac{du}{dx} = \frac{du}{dy}\frac{dy}{dx},
$$

So

$$
\frac{d}{dx}y^n = \left(\frac{d}{dy}y^n\right)\frac{dy}{dx} = ny^{n-1}\frac{dy}{dx}.
$$

On the right hand side of the equation we have $\dfrac{d}{dx}x^m = mx^{m-1}$, so we end up with:

$$
ny^{n-1}\frac{dy}{dx} = mx^{m-1}.
$$

We're left with only one unknown quantity in this equation — $\dfrac{dy}{dx}$, which is exactly what we're trying to find. Can we solve for $\dfrac{dy}{dx}$ and use this to find the derivative of $y = x^{m/n}$? We can, but we need to use a lot of algebra to do it.

By dividing both sides by $ny^{n-1}$ we get:

$$
\frac{dy}{dx} = \frac mn \cdot \frac{x^{m-1}}{y^{n-1}}.
$$

This looks promising, but we want our answer in terms of $x$ alone, without any $y$'s mixed in. To get rid of the $y$ we can now substitute $x^{m/n}$ for $y$. (We couldn't have done this before taking the derivative because we don't know how to take the derivative of $x^{m/n}$ — that's the whole point!)

$$
\begin{aligned}
\frac{dy}{dx} &= \frac mn \cdot \frac{x^{m-1}}{\left(x^{m/n}\right)^{n-1}} = \frac mn \cdot \frac{x^{m-1}}{x^{m(n-1)/n}} = \frac mn x^{(m-1) - \frac{m(n-1)}{n}} \\
&= \frac mn x^{\frac{n(m-1) - m(n-1)}{n}} = \frac mn x^{\frac{nm - n - nm + m}{n}} = \frac mn x^{\frac{m - n}{n}}.
\end{aligned}
$$

So

$$
\frac{dy}{dx} = \frac mn x^{\frac mn - 1}.
$$

This is the answer we were hoping to get! We now know that for any rational number $a$, the derivative of $x^a$ is $ax^{a-1}$.

(*Translator's note: The original text writes $(x - \Delta x)^{m/n}$ here; by the definition of the derivative it should be $(x + \Delta x)^{m/n}$, and this translation has been corrected accordingly.*)
