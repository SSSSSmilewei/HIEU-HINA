# The Exponential Function, Its Derivative, and Its Inverse

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Definition of ex

Recall that:

$$
M(a) = \lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x}
$$

is the value for which $\dfrac{d}{dx}a^x = M(a)a^x$, the value of the derivative of $a^x$ when $x = 0$, and the slope of the graph of $y = a^x$ at $x = 0$. We need to know what $M(a)$ is in order to find out what the derivative of $a^x$ is. It turns out that the easiest way to understand $M(a)$ is to give up trying to calculate it and instead **define $e$ as the number such that $M(e) = 1$**.

Leaving aside the question of whether such a number $e$ exists, let's discuss what such a number would do for us. Since $M(e) = 1$,

$$
\frac{d}{dx}e^x = e^x.
$$

This is an incredibly important formula and is the only thing we've said so far this lecture that you need to memorize. Also, the tangent line to $y = e^x$ at $x = 0$ has slope 1. You can confirm this by plugging $x = 0$ into $\dfrac{d}{dx}e^x = e^x$.

But we still don't know what $e$ is, or even if there is such a number. How do we know that there is any number $a$ for which the slope of the tangent line to $y = a^x$ is 1 when $x = 0$?

First notice that as the base $a$ increases, the graph of $y = a^x$ gets steeper. Is the slope ever 1?

If $a = 1$, $a^x = 1$ for all $x$ and the slope of the tangent line to the (very simple) graph at $x = 0$ is 0. Although we may not be able to compute the slope exactly, we can use secant lines to estimate the slope $M(a)$ for $a = 2$ and $a = 4$ geometrically. Look at the graph of $2^x$ in Fig. 1. The secant line from $(0, 1)$ to $(1, 2)$ of the graph $y = 2^x$ has slope 1. We can see from the picture that the slope of $y = 2^x$ at $x = 0$ is less than the slope of this secant line: $M(2) < 1$ (see Fig. 1).

> Figure 1: The graph of $y = 2^x$. The secant line from $(0, 1)$ to $(1, 2)$ has slope 1, while the slope $M(2)$ of the tangent line at $x = 0$ is smaller: $M(2) < 1$.

Next, look at the graph of $4^x$ in Fig. 2. The secant line from $\left(-\frac12, \frac12\right)$ to $(0, 1)$ of the graph $y = 4^x$ has slope 1. We see that the slope of $y = 4^x$ at $x = 0$ is greater than the slope of the secant line, so $M(4) > 1$ (see Fig. 2).

(*Translator's note: In the original text the second endpoint of the secant line is printed as $(1, 0)$; it should be $(0, 1)$, and the translation has been corrected.*)

> Figure 2: The graph of $y = 4^x$. The secant line from $\left(-\frac12, \frac12\right)$ to $(0, 1)$ has slope 1, while the slope $M(4)$ of the tangent line at $x = 0$ is larger: $M(4) > 1$.

Assuming the function $M$ is continuous, we conclude that somewhere in between 2 and 4 there is a base whose slope at $x = 0$ is 1.

Thus we can define $e$ to be the number such that

$$
M(e) = 1
$$

this number is unique; or, to put it another way,

$$
\lim_{h \to 0} \frac{e^h - 1}{h} = 1;
$$

or, to put it yet another way,

$$
\frac{d}{dx}(e^x) = 1 \quad \text{ at } x = 0 \text{}.
$$

Another way to convince ourselves that $e$ must exist is to start with the graph of $f(x) = 2^x$ (recalling that $M(2) < 1$) and think about the function $f(kx) = 2^{kx}$. As $k$ increases, the graph of $y = f(kx)$ is compressed horizontally and the slope of its tangent line at $x = 0$ continuously grows steeper (equal to $k \cdot M(2)$). When $k = 2$, $2^{2x} = 4^x$, and the slope is already greater than 1. So, for some value of $k$ between 1 and 2, the slope of that tangent line must be exactly 1. Therefore $e$ exists, and it is between $2^1 = 2$ and $2^2 = 4$.

## Clip 2: Natural Log

Recall that $M(a) = \displaystyle\lim_{\Delta x \to 0} \frac{a^{\Delta x} - 1}{\Delta x}$ is the value for which $\dfrac{d}{dx}a^x = M(a)a^x$. To understand $M(a)$ better, we study the **natural logarithm** function $\ln x$, which is the inverse of the function $e^x$. This function is defined as follows:

$$
\text{if } y = e^x, \text{ then } \ln y = x;
$$

or

$$
\text{if } w = \ln x, \text{ then } e^w = x.
$$

Before we go any further, let's review some properties of this function:

$$
\ln(x_1x_2) = \ln x_1 + \ln x_2, \qquad \ln 1 = 0, \qquad \ln e = 1.
$$

These can be derived from the definition of $\ln x$ as the inverse of the function $e^x$, the definition of $e$, and the rules of exponents we reviewed at the start of lecture.

We can also figure out what the graph of $\ln x$ must look like. We know roughly what the graph of $e^x$ looks like, and the graph of $\ln x$ is just the reflection of that graph across the line $y = x$. Try sketching the graph of $\ln x$ yourself.

You should notice the following important facts about the graph of $\ln x$. Since $e^x$ is always positive, the domain (set of possible inputs) of $\ln x$ includes only the positive numbers, and the entire graph of $\ln x$ lies to the right of the $y$-axis. Since $e^0 = 1$, $\ln 1 = 0$ and the graph of $\ln x$ goes through the point $(1, 0)$. And finally, since the slope of the tangent line to $y = e^x$ is 1 where the graph crosses the $y$-axis, the slope of the graph of $y = \ln x$ must be $1/1 = 1$ where the graph crosses the $x$-axis.

We know that $\dfrac{d}{dx}e^x = e^x$. To find $\dfrac{d}{dx}\ln x$ we'll use implicit differentiation as we did in previous lectures.

We start with $w = \ln x$ and compute $\dfrac{dw}{dx} = \dfrac{d}{dx}\ln x$. We don't have a good way to do this directly, but since $w = \ln x$, we know $e^w = e^{\ln x} = x$. We now use implicit differentiation to take the derivative of both sides of this equation:

$$
\frac{d}{dx}(e^w) = \frac{d}{dx}(x) \;\Longrightarrow\; \frac{d}{dw}(e^w)\frac{dw}{dx} = 1 \;\Longrightarrow\; e^w\frac{dw}{dx} = 1 \;\Longrightarrow\; \frac{dw}{dx} = \frac{1}{e^w} = \frac1x.
$$

So

$$
\frac{d}{dx}(\ln x) = \frac1x.
$$

This is another formula worth memorizing.

## Clip 3: Derivative of ax

We now want to learn to differentiate any exponential function $a^x$. There are two roughly equivalent methods we can use:

**Method 1: Convert $a^x$ to something with base $e$ and use the chain rule.**

Because $\ln x$ is the inverse function to $e^x$ we can rewrite $a$ as $e^{\ln a}$. Thus:

$$
a^x = \left(e^{\ln a}\right)^x = e^{x\ln a}.
$$

That looks like it might be tricky to differentiate. Let's work up to it:

$$
\frac{d}{dx}e^x = e^x, \qquad \frac{d}{dx}e^{3x} = 3e^{3x} \quad (\text{by the chain rule}).
$$

Remember, $\ln a$ is just a constant like 3, not a variable. Therefore:

$$
\frac{d}{dx}e^{(\ln a)x} = (\ln a)e^{(\ln a)x}, \qquad\text{i.e.}\qquad \frac{d}{dx}a^x = (\ln a)a^x.
$$

This is a common type of calculation; you should practice it until you are comfortable with it. You may either memorize the formulas for $\dfrac{d}{dx}e^{kx}$ and $\dfrac{d}{dx}a^x$ or re-derive them every time you need them.

Recall that $\dfrac{d}{dx}a^x = M(a) \cdot a^x$. So finally we know the value of $M(a)$:

$$
M(a) = \ln a.
$$

## Clip 4: The Most Natural Logarithmic Function

At times in your life you might find yourself tempted to use logarithmic functions with bases other than $e$; for example, $\log_2 n$ or $\log_{10} r$. We claim that $\ln x$—the natural logarithm, or log base $e$—is the most natural choice of logarithmic function.

Today's example is from the field of economics. Imagine that the price of a stock you own goes down by a dollar; how does that affect you?

That depends on a lot of things. In particular, it depends on whether the original stock price was a dollar or a hundred dollars.

As another example, at the time this lecture was given the London Exchange FTSE index had closed down 27.9 points. This statistic is almost meaningless unless you know the actual total of the index, which was 6,432 at the time.

A more meaningful statistic is the change in the price divided by the price:

$$
\frac{\Delta p}{p} = \frac{27.9}{6432} \approx 0.43\%.
$$

This tells us that the FTSE index dropped by 0.43% of its total value today.

A day is a relatively short time in the life of an investment, so if the price $p$ is a function of time $t$ with $\Delta t = 1$ day,

$$
\frac{\Delta p}{1 \text{ day}} \approx \frac{dp}{dt} = p'.
$$

So instead of looking at $\dfrac{\Delta p}{p}$ we could discuss $\dfrac{p'}{p}$, which is just the derivative of the natural log of $p$:

$$
\frac{p'}{p} = (\ln p)'.
$$

This is the formula for **logarithmic differentiation**, and it is used all the time by economists and people who model prices of things.

There's no point in using log base ten or log base two, because when you take the derivative of those functions you get an extra constant factor in the denominator:

$$
(\log_{10} p)' = \frac{p'}{p\ln 10}.
$$

This is just one example—any variable that has to do with ratios is going to involve logarithms. We'll see more of this when we study applications of derivatives. You may have guessed this already; the derivative of $\ln x$ is quite elegant and simple. The most elegant and simple ideas are often the most powerful, as well.
