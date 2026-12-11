# Power Series

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Power Series

Our last subject will be **power series**. We've seen one power series:

$$
1 + x + x^2 + x^3 + \cdots = \frac{1}{1 - x} \qquad (|x| < 1).
$$

This is our geometric series, with $x$ in place of $a$. We'll now see why the sum should equal $\dfrac{1}{1 - x}$.

Suppose that, for some number $S$,

$$
1 + x + x^2 + x^3 + \cdots = S.
$$

Multiply both sides of this equation by $x$:

$$
x + x^2 + x^3 + x^4 + \cdots = Sx.
$$

Now subtract the two equations.

$$
\begin{array}{rcccccl}
1 & + & x & + & x^2 & + \; x^3 + \cdots & = S \\
 & & x & + & x^2 & + \; x^3 + \cdots & = Sx \\
\hline
1 & + & 0 & + & 0 & + \; 0 + \cdots & = S - Sx
\end{array}
$$

Lots of terms cancel! Continuing, we get:

$$
1 = S - Sx = S(1 - x) \;\Longrightarrow\; \frac{1}{1 - x} = S.
$$

There is a flaw in this reasoning—it only works if $S$ exists. For example, if $x = 1$ this technique tells us that $\infty - \infty = \infty - \infty$. This is not a useful result.

This line of reasoning leads to a correct answer exactly when the series converges—in other words, when $|x| < 1$.

## Clip 2: General Power Series

We now know exactly which geometric series converge and, if they do converge, what they converge to. Our next step is to extend this result to cover all power series. In general, a **power series** is a series of the form

$$
a_0 + a_1x + a_2x^2 + a_3x^3 + \cdots = \sum_{n=0}^\infty a_nx^n
$$

.

As with geometric series, there's a very simple rule that tells us when power series converge. The series converges when $-R < x < R$ for some “magic number” $R$ called the **radius of convergence**. The value of $R$ depends on the values of the coefficients $a_i$. When $|x| > R$, the sum $\sum a_nx^n$ diverges. When $|x| = R$ the series might or might not converge—we won't deal with this case in this course.

What always happens is that for $|x| < R$, the values $|a_nx^n|$ tend to 0 exponentially fast. When $|x| > R$, the values $|a_nx^n|$ won't tend to 0 at all. For example, when $x = 1/2$ the geometric series is

$$
1 + \frac12 + \frac14 + \frac18 + \cdots
$$

We're adding together numbers that get smaller and smaller. When $x = 2$ the numbers in our summation get bigger and bigger:

$$
1 + 2 + 4 + 8 + \cdots
$$

**Question**: How can you tell when the numbers $a_nx^n$ are declining exponentially fast?

**Answer**: Any time the power series converges (within the radius of convergence), the numbers $a_nx^n$ decline exponentially fast. This is because of the power $x^n$ in each term.

**Question**: How do you find $R$?

**Answer**: There's a long discussion of this question in many textbooks, but you won't need it. (In this course) the radius of convergence will always be 1 or infinite, or as obvious as it is for the geometric series.
