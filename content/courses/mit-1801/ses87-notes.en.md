# L'Hospital's Rule

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to L&rsquo;Hospital&rsquo;s Rule

In this final unit we tie up some loose ends related to calculus and limits. Our first topic is **L'Hôpital's rule**, which is useful for understanding multiplication and division by infinity.

L'Hôpital is also written L'Hospital; the French circumflex accent indicates that the letter s has been omitted, so the two spellings are equivalent. The two spellings are pronounced identically, with a long o and a silent s.

L'Hôpital's rule is used to calculate limits of expressions like:

$$
x\ln x \quad (x \to 0^+), \qquad xe^{-x} \quad (x \to \infty), \qquad \frac{\ln x}{x} \quad (x \to \infty).
$$

We could use a calculator to guess what these limits are, but L'Hôpital's rule gives us a systematic and provable way of finding the limits.

## Clip 2: Elementary Example of L&rsquo;Hospital&rsquo;s Rule

We begin by applying L'Hôpital's rule to a problem we could have solved earlier:

$$
\lim_{x \to 1} \frac{x^{10} - 1}{x^2 - 1}.
$$

We listed some categories of limits at the beginning of the course; this falls into the category of "interesting limits" because if we just plug in $x = 1$ we get $\dfrac00$. This is called an **indeterminate form**.

To find the limit using techniques we already know, we'd do the following:

$$
\lim_{x \to 1} \frac{x^{10} - 1}{x^2 - 1} = \lim_{x \to 1} \frac{(x^{10} - 1)/(x - 1)}{(x^2 - 1)/(x - 1)}.
$$

We could calculate $(x^{10} - 1)/(x - 1)$ using long division, but that's a long calculation. We can find this limit more quickly using calculus.

We've used calculus to understand a fraction in indeterminate form when we studied the difference quotient. If $f(x) = x^{10} - 1$, then $f(1) = 0$ and the difference quotient is

$$
\frac{f(x) - f(1)}{x - 1} = \frac{x^{10} - 1}{x - 1}.
$$

We know from our studies of difference quotients that:

$$
\lim_{x \to 1} \frac{f(x) - f(1)}{x - 1} = f'(1).
$$

We conclude that:

$$
\lim_{x \to 1} \frac{x^{10} - 1}{x - 1} = f'(1) = 10.
$$

Our expression

$$
\frac{x^{10} - 1}{x^2 - 1} = \frac{(x^{10} - 1)/(x - 1)}{(x^2 - 1)/(x - 1)}
$$

describes a ratio of difference quotients, so if $g(x) = x^2 - 1$ this line of reasoning tells us that:

$$
\lim_{x \to 1} \frac{x^{10} - 1}{x^2 - 1} = \lim_{x \to 1} \frac{(x^{10} - 1)/(x - 1)}{(x^2 - 1)/(x - 1)} = \frac{\lim_{x \to 1}\bigl((x^{10} - 1)/(x - 1)\bigr)}{\lim_{x \to 1}\bigl((x^2 - 1)/(x - 1)\bigr)} = \frac{f'(1)}{g'(1)} = \frac{10}{2} = 5.
$$

Dividing by $x - 1$ and interpreting the fraction as a ratio of difference quotients enabled us to solve the problem by taking two easy derivatives and saved us from a lengthy exercise in long division.

## Clip 3: Why L&rsquo;Hospital&rsquo;s Rule Works

Suppose we're considering an indeterminate limit:

$$
\lim_{x \to a} \frac{f(x)}{g(x)},
$$

that is, $f(a) = g(a) = 0$.

We do the same thing we did in the previous example:

$$
\lim_{x \to a} \frac{f(x)}{g(x)} = \lim_{x \to a} \frac{f(x)/(x - a)}{g(x)/(x - a)} = \frac{\lim_{x \to a}\bigl(f(x)/(x - a)\bigr)}{\lim_{x \to a}\bigl(g(x)/(x - a)\bigr)} = \frac{\lim_{x \to a}\frac{f(x) - f(a)}{x - a}}{\lim_{x \to a}\frac{g(x) - g(a)}{x - a}} \quad (f(a) = g(a) = 0) = \frac{f'(a)}{g'(a)}.
$$

We can use this formula to calculate limits of indeterminate expressions provided that $g'(a) \ne 0$.

**Question**: Is there a more intuitive way to understand this rule?

**Answer**: There are other ways to understand the rule, but none that are much more intuitive than this. It helps to understand these other ways as well. For example, we'll soon see how we can derive L'Hôpital's rule by looking at the linearizations of $f$ and $g$ at $a$.

## Clip 4: L&rsquo;Hospital&rsquo;s Rule, Version 1

$$
\lim_{x \to a} \frac{f(x)}{g(x)} = \lim_{x \to a} \frac{f'(x)}{g'(x)},
$$

provided $f(a) = g(a) = 0$ and the right hand limit exists.

This version of L'Hôpital's rule is similar to but better than the rule we just derived; it lets us get rid of the restriction $g'(a) \ne 0$.

This is practically the same thing we did in computing $\displaystyle\lim_{x \to 1} \frac{x^{10} - 1}{x^2 - 1}$. First, we took the derivative of the numerator and denominator separately (do not apply the quotient rule here!):

$$
\lim_{x \to 1} \frac{x^{10} - 1}{x^2 - 1} = \lim_{x \to 1} \frac{10x^9}{2x}.
$$

Next, we found the limit as $x$ approaches 1:

$$
\lim_{x \to 1} \frac{10x^9}{2x} = \frac{10}{2} = 5.
$$

Instead of evaluating $\dfrac{x^{10} - 1}{x^2 - 1}$, we took derivatives and instead evaluated $\dfrac{10x^9}{2x}$, which is much simpler. This is typical of L'Hôpital's rule.
