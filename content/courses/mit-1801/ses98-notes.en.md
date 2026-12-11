# Taylor's Series

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Taylor&rsquo;s Series

Why are we looking at power series? If we reverse the equation for the geometric series:

$$
\frac{1}{1 - x} = 1 + x + x^2 + x^3 + \cdots,
$$

we get a description of $\dfrac{1}{1 - x}$ in terms of a series. In fact, we can represent all of the functions we've encountered in this course in terms of series.

The technique is similar to the use of a decimal expansion to represent $1/3$ or $\sqrt2$. When we describe a function like $e^x$ or $\arctan x$ in terms of a series we can approximate and manipulate those functions as easily as we do polynomial functions.

**Rules for convergent power series**

What sorts of manipulations might we want to perform? Addition, multiplication, division, substitution (composition), integration and differentiation. The rules for manipulation of power series are essentially the same as those for manipulating polynomials!

$$
f(x) + g(x), \quad f(x) \cdot g(x), \quad f(g(x)), \quad f(x)/g(x), \quad \frac{d}{dx}f(x), \quad \int f(x)\,dx.
$$

We can do all of these with power series; in this class integration and differentiation will be the most interesting manipulations.

We take the derivative of a power series just as we do for polynomials:

$$
\frac{d}{dx}(a_0 + a_1x + a_2x^2 + a_3x^3 + \cdots) = a_1 + 2a_2x + 3a_3x^2 + \cdots
$$

Similarly, the formula for the integral of a power series is:

$$
\int (a_0 + a_1x + a_2x^2 + a_3x^3 + \cdots)\,dx = c + a_0x + \frac{a_1x^2}{2} + \frac{a_2x^3}{3} + \frac{a_3x^4}{4} + \cdots
$$

Here the arbitrary constant $c$ takes the place of the constant term in the new series.

**Question**: Is that a series or a polynomial?

**Answer**: It's a polynomial if it ends; if it goes on infinitely far then it's a series.

**Question**: You can add up terms of $x$ in a series?

**Answer**: When we introduced series we described them as infinite sums of numbers. At the start of this class we rewrote the geometric series using the variable $x$ in place of the "constant value" $a$. When we plug in a value for $x$ we get a sum of infinitely many numbers, so as long as we remember that $x$ is a placeholder for a numerical value there's no problem.

In other words, what we're working with here are functions of $x$. These functions are defined for values of $x$ inside the radius of convergence and undefined for values of $x$ that are too large, just as the function $f(x) = \sqrt x$ is defined for positive values of $x$ and undefined for $x < 0$.

Power series are infinite sums of powers of $x$, with coefficients. People also study and use series that are infinite sums of sines and cosines (Fourier series) and lots of other series, but we're only going to study power series here.

## Clip 2: Taylor&rsquo;s Formula

Taylor's formula describes how to get power series representations of functions. The function $e^x$ doesn't look like a polynomial; we have to figure out what the values of $a_i$ have to be in order to describe $e^x$ as a series.

**Taylor's formula** says that given any function $f$ for which the $n$th derivative $x$ exists for $f^{(n)}(x)$ near 0, then

$$
f(x) = \sum_{n=0}^\infty \frac{f^{(n)}(0)}{n!}x^n.
$$

(Strictly speaking, we also need the series to converge to $f$ itself; see the examples for this session.) We'll learn how to use it soon.

Why should this work? Suppose that:

$$
f(x) = a_0 + a_1x + a_2x^2 + a_3x^3 + a_4x^4 + \cdots
$$

Then:

$$
\begin{aligned}
f'(x) &= a_1 + 2a_2x + 3a_3x^2 + 4a_4x^3 + \cdots, \\
f''(x) &= 2a_2 + 3 \cdot 2a_3x + 4 \cdot 3a_4x^2 + \cdots, \\
f^{(3)}(x) &= 3 \cdot 2a_3 + 4 \cdot 3 \cdot 2a_4x + \cdots
\end{aligned}
$$

Evaluating each of these at 0 we see that: $f(0) = a_0$, $f'(0) = a_1$, $f''(0) = 2a_2$ and $f^{(3)}(0) = 3 \cdot 2a_3$. Solving for $a_3$ we get $a_3 = \dfrac{f^{(3)}(0)}{3 \cdot 2 \cdot 1}$ and in general:

$$
a_n = \frac{f^{(n)}(0)}{n!},
$$

where:

$$
n! = n \cdot (n - 1) \cdot (n - 2) \cdots 1.
$$

We define $0! = 1$ because that makes our formulas work nicely.

## Clip 3: Taylor&rsquo;s Formula Examples

Recall that Taylor's formula says:

$$
f(x) = \sum_{n=0}^\infty \frac{f^{(n)}(0)}{n!}x^n.
$$

**Example**: $e^x$.

If $f(x) = e^x$ then $f'(x) = e^x$, $f''(x) = e^x$, and so on. This means that $n$ for any $f^{(n)}(0) = e^0 = 1$. Taylor's formula tells us that:

$$
e^x = \sum_{n=0}^\infty \frac{1}{n!}x^n.
$$

In particular, we know that:

$$
e^1 = \sum_{n=0}^\infty \frac{1}{n!}, \qquad \text{i.e.} \qquad e = 1 + 1 + \frac{1}{2!} + \frac{1}{3!} + \frac{1}{4!} + \frac{1}{5!} + \cdots
$$

We finally have a straightforward way to compute the value of $e$.

**Example**: $\sin x$, $\cos x$.

You may recall from the sessions on linear and quadratic approximation that

$$
\sin x \approx x \qquad \text{and} \qquad \cos x \approx 1 - \frac{x^2}{2}.
$$

We can use Taylor's formula to complete these formulas:

$$
\sin x = x - \frac{x^3}{3!} + \frac{x^5}{5!} - \frac{x^7}{7!} + \cdots, \qquad \cos x = 1 - \frac{x^2}{2!} + \frac{x^4}{4!} - \frac{x^6}{6!} + \cdots
$$

You may feel that these are hard to memorize, especially since we skipped some steps in their derivation. Try to use their similarities to help you remember them. The exponential function has a power series in which all the $a_i \cdot i! = 1$ (i.e. the coefficients are $\frac{1}{n!}$). The power series expansion of sine has all the odd powers with alternating signs. The series for cosine has all the even powers with alternating signs. All three functions are part of the same family.
