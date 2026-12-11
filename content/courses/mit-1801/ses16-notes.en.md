# The Derivative of a^x

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Differentiating Logs and Exponentials

We finally discuss derivatives of exponential and logarithmic functions. These are probably the only functions you're aware of that you're still unable to differentiate. Logs and exponentials are as fundamental as trigonometric functions, if not more so.

## Clip 2: Exponent Review

We start out with "base" number $a$. This number $a$ must be positive, and we're going to assume $a > 1$ to make it easier to draw graphs.

What is the derivative of $a^x$? We'll start to answer this question by reviewing what we know about exponents.

To begin with, we know that

$$
a^0 = 1; \qquad a^1 = a; \qquad a^2 = a \cdot a; \qquad a^3 = a \cdot a \cdot a; \qquad \ldots
$$

In general,

$$
a^{x_1 + x_2} = a^{x_1}a^{x_2}.
$$

Together with the first two properties, this describes the exponential function $a^x$.

From these properties, we can derive

$$
\left(a^{x_1}\right)^{x_2} = a^{x_1x_2},
$$

and we can easily evaluate $a^n$ for any positive integer $n$. For negative integers, we can see from the fact that $a^m \cdot a^{-m} = a^{m - m} = 1$ that $a^{-m} = \dfrac{1}{a^m}$.

We want to be able to evaluate $a^x$ for **any** number $x$; not just for integers. We start by defining $a^x$ for rational values of $x$:

$$
a^{p/q} = \sqrt[q]{a^p} \qquad (p, q \text{ are integers}).
$$

Since $a^{1/2} \cdot a^{1/2} = a^1 = \sqrt a \cdot \sqrt a$, this seems like a reasonable definition.

All that's left is to define $a^x$ for irrational numbers; we do this by "filling in" the gaps in the function to make it continuous. This is what your calculator does when you ask it for the value of $3^{\sqrt2}$ or $2^\pi$. It can't give you an exact answer, so it gives you a decimal (rational) number very close to the exact answer.

Take some time and sketch the graph of $2^x$ to "get a feel" for how exponential functions work.

## Clip 3: Difference Quotient of ax

Our goal is to calculate the derivative $\dfrac{d}{dx}a^x$. It's going to take us a while.

We start by writing down the definition of the derivative

$$
\frac{d}{dx}a^x = \lim_{\Delta x \to 0} \frac{a^{x + \Delta x} - a^x}{\Delta x}.
$$

We can use the rule $a^{x_1 + x_2} = a^{x_1}a^{x_2}$ to factor out $a^x$:

$$
\frac{d}{dx}a^x = \lim_{\Delta x \to 0} \frac{a^x a^{\Delta x} - a^x}{\Delta x} = \lim_{\Delta x \to 0} a^x\frac{a^{\Delta x} - 1}{\Delta x}.
$$

As we're taking this limit, we're holding $a$ and $x$ fixed while $\Delta x$ changes (approaches zero). This means that for the purposes of taking this limit, $a^x$ is a constant. We can therefore factor the constant multiple out of the limit to get:

$$
\frac{d}{dx}a^x = a^x\lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x}.
$$

We've made a good start at finding the derivative of $a^x$; let's look at what we have so far. We can see from our calculations that $\dfrac{d}{dx}a^x$ is $a^x$ times some multiple whose value we don't yet know. Let's call that multiple $M(a)$:

$$
M(a) = \lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x}.
$$

Using this definition of $M(a)$, we can say that $\dfrac{d}{dx}a^x = M(a)a^x$.

## Clip 4: Slope of ax at 0

We defined a function $M(a)$ as follows:

$$
M(a) = \lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x}.
$$

This definition allows us to say that $\dfrac{d}{dx}a^x = M(a)a^x$. In order to understand the derivative of $a^x$ we must understand $M(a)$; we next look at two different ways of thinking about $M(a)$.

First, if we plug $x = 0$ in to the definition of the derivative of $a^x$ we get

$$
\left.\frac{d}{dx}a^x\right|_{x = 0} = \lim_{\Delta x \to 0} \frac{a^{0 + \Delta x} - a^0}{\Delta x} = \lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x} = M(a)
$$

(or we could simply observe that $\left.\dfrac{d}{dx}a^x\right|_{x = 0} = M(a)a^0 = M(a)$). So $M(a)$ is the value of the derivative of $a^x$ when $x = 0$.

Remember that the derivative tells us the slope of the tangent line to the graph. So $M(a)$ can also be thought of as the slope of the graph of $y = a^x$ at $x = 0$.

Note that the shape of the graph of $a^x$ depends on the choice of $a$, so for different values for $a$ we'll get different tangent lines and different values for $M(a)$.

Because $\dfrac{d}{dx}a^x = M(a)a^x$, we only need to know the slope of the line tangent to the graph at $x = 0$ in order to figure out the slope of the tangent line at any point on the graph!

Remember that when we computed the derivative of the sine function we worked hard to compute the value of $\displaystyle\lim_{x \to 0} \frac{\sin x}{x}$. This value is just the derivative of $\sin x$ when $x = 0$ — check this yourself by writing down the definition of the derivative of $\sin x$ and replacing $x$ by 0. In order to get a general formula for the derivative of the sine function we first had to know the value of its derivative when $x = 0$.

The formula for $a^{x + \Delta x}$ is simpler than the one for $\sin(x + \Delta x)$, so the first part of our calculation of $\dfrac{d}{dx}a^x$ was easier than the corresponding calculation for $\sin x$. But when we try to compute

$$
M(a) = \lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x}
$$

we get stuck. We were able to use radians and the unit circle to find $\displaystyle\lim_{x \to 0} \frac{\sin x}{x}$,

> Figure 1: Geometric definition of $M(a)$: $M(a)$ is the slope of the tangent line to the graph of $y = a^x$ at $x = 0$ (i.e. at the point $(0, 1)$).

but we don't have a good way to find the exact slope of the tangent line to $y = a^x$ at $x = 0$.
