# Review for Exam 3

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Questions on Exam III

The Unit 3 Exam will consist of five questions. It will be very similar to the Fall 2005 exam.

1. Calculate Definite Integrals (via FTC and Substitution)
2. Numerical Approximation: Riemann sums, the trapezoidal rule, Simpson's rule.
3. Areas/Volumes
4. Other Cumulative Sums (Average Value, Probability, Work)
5. Sketch the graph of $F(x) = \displaystyle\int_a^x f(t)\,dt$.

## Clip 2: Types of Riemann Sums

**Question:** For Riemann sums, what's the difference between upper and lower, and right and left?

**Answer:** If you take a function like $f(x) = \dfrac1x$ and break it up into pieces, the **lower sum** is the sum of the areas of rectangles which are always lower than the graph of the function; see Figure 1. The **right sum** is the sum of the areas of rectangles whose heights are $f\bigl((i + 1)\Delta x\bigr)$. If the values of $f$ are positive, the upper right corner of each rectangle lies on the graph of $f$.

> Figure 1: The lower sum for $f(x) = \frac1x$ between 1 and 2: the rectangles all lie below the curve.

For a continuously decreasing function like $\dfrac1x$, the lower sum equals the right sum, and the upper sum equals the left sum.

If the graph of the function "wiggles" up and down, the upper sum will be the sum of the areas of rectangles whose height is the maximum value the function achieves on each small interval. The maximum could be achieved at the left endpoint, the right endpoint, or somewhere in the middle of the interval.

**Question:** If the function is increasing, then the lower sum is the left sum?

**Answer:** Correct. It's the exact opposite of the situation with an increasing function.

## Clip 3: Asymptotes of Antiderivatives

**Question:** Suppose that the function $F(x) = \displaystyle\int_a^x f(t)\,dt$ in question 5 has a horizontal asymptote. How do we tell where, or even if, there's an asymptote?

**Answer:** The questions about $F(x) = \displaystyle\int_a^x f(t)\,dt$ are generally the trickiest problems. During the exam you probably won't be able to figure out what happens to the function as $x$ goes to infinity. Just deciding whether there is an asymptote or not is a serious question which we'll address at the very end of the course (improper integrals).

## Clip 4: Choosing a Technique

**Question:** How will we know which method to use on the exam?

**Answer:** You'll need all three methods of Riemann sums, trapezoidal rule and Simpson's rule.

Volumes of revolution always depend on a two dimensional diagram which you should be able to figure out. (There won't be any volumes as complicated as the surface $e^{-r^2}$ on the exam.)

Once you've got the two dimensional diagram for a volume or area calculation, you'll have a choice between integrating with respect to $x$ or $y$. If there's some choice that seems reasonable but makes the problem very hard, you might get a hint suggesting you use the washer method, for example. If, on the other hand, there's one choice that's reasonable and another that's obviously very difficult, you may be left to figure out which is the right choice on your own.

For example, suppose you're looking at the volume formed by rotating the region $0 < y < x - x^3$ ($0 \le x \le 1$; see Figure 1) about the $y$-axis.

> Figure 1: The region $0 < y < x - x^3$, with $x$ from 0 to 1.

We have to choose whether to integrate with respect to $x$ or with respect to $y$. If we choose to integrate with respect to $x$, we'll be adding up volumes of cylindrical shells with thickness $dx$ and height $x - x^3$:

$$
\int_0^1 2\pi x(x - x^3)\,dx.
$$

When we reach this point, we know we've made a good choice, because this is an easy integral to calculate.

If, on the other hand, we decided to integrate with respect to $y$, we'd be adding up volumes of "washers"—disks with circular holes in their centers. (See Figure 2.) Using the washer method, we get the following formula for the volume:

$$
\int \pi(x_2^2 - x_1^2)\,dy.
$$

We can already see that this is more complicated than the other, but let's discuss another step of the calculation to see how much more complicated. To compute this integral, we'll need to solve $y = x - x^3$ for $x$ in terms of $y$. It's not easy to solve $x^3 - x + y = 0$; you won't be able to do it during the test. So integrating with respect to $y$ is the wrong choice for this problem.

> Figure 2: Rotate this horizontal rectangle (from $x_1$ to $x_2$) about the $y$-axis to get a washer-shaped volume.
