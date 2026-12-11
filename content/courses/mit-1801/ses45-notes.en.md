# A Few Easy Integrals

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Simple Definite Integrals

We'll do two more (much easier) examples so that we can see the pattern in these calculations.

**Example**: $f(x) = x$

Compute $\displaystyle\int_0^b f(x)\,dx$.

> Figure 1: The area under the curve is $\displaystyle\int_0^b x\,dx$: the triangle enclosed by the line $y = x$ and the $x$-axis between 0 and $b$, whose base and height are both $b$.

Looking at Figure 1, we see that the area under the curve is just a triangle with area

$$
\frac12 \cdot \underbrace{b}_{\text{bottom}} \cdot \underbrace{b}_{\text{height}} = \frac12b^2.
$$

We conclude that $\displaystyle\int_0^b x\,dx = \frac12b^2$ without doing any elaborate summing, because we happen to know this area.

**Example**: $f(x) = 1$

This is by far the most important example, but by the time you get to 18.02 and multivariable calculus, you will have forgotten this calculation.

The graph of the function is just a horizontal line. The area under that line between 0 and $b$ is the area of a rectangle with length $b$ and height 1. In other words,

$$
\int_0^b 1\,dx = b.
$$

## Clip 2: Summary of Examples

Now let's look at our results, comparing the function $f(x)$ to the area $\displaystyle\int_0^b f(x)\,dx$ under the graph of $f$ between 0 and $b$:

| $f(x)$ | $\displaystyle\int_0^b f(x)\,dx$ |
|---|---|
| $x^2$ | $b^3/3$ |
| $x = x^1$ | $b^2/2$ |
| $1 = x^0$ | $b = b^1/1$ |

It looks as if a good guess for $\displaystyle\int_0^b x^3\,dx$ is $b^4/4$, and in fact this guess is correct.

Historically, Archimedes figured out the area under a parabola in the third century B.C. He used a much more complicated method than the one described here, and his method was so brilliant that it may have set back mathematics by 2,000 years. It was so difficult that people couldn't see this pattern, and couldn't see that these kinds of calculations can be easy. They couldn't get to the cubic, and even when they did, they were struggling with everything else. It wasn't until calculus fit everything together that people were able to make real progress on calculating these areas.

We now have easy methods for computing these quantities; we will not have to labor to build pyramids to calculate all of them. We will be able to do it so easily that it will happen as fast as you differentiate.
