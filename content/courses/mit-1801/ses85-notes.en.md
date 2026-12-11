# Review for Test 4

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Review for Test IV

Test 4 will test the following concepts:

1. Techniques of Integration (55%)
   - Trig substitution and trig integrals.
   - Integration by parts.
   - Partial fractions.
2. Parametric Curves (45%)
   - Arc length.
   - Area of surfaces of revolution.
   - Polar coordinates, including area.

There are six problems on the test; they are somewhat similar to the questions on the sample test.

## Clip 2: Student Questions on Test IV

**Question**: Did we do arc length in polar coordinates?

**Answer**: No, we did not. For example, we'd need to know about arc length in polar coordinates in order to predict the speed of a comet, but that topic won't be on this exam.

**Question**: Will we be asked to sketch graphs of curves like $r = \sin 3\theta$?

**Answer**: For a problem this complicated there are two possibilities. Either we take a long time to sketch it out, or we get a hint that the curve traces out a three-leafed rose.

In general, we won't be told which techniques of integration to use to compute the integrals on the test. However, for integrals we're likely to get stuck on, we'll get a hint or instructions on how to proceed (or not to proceed).

In setting up integrals from the latter half of the unit we'll always need to do three key steps: finding the lower limit, the upper limit, and the integrand. The next step is to evaluate the integral, which may or may not be required on the test (or possible).

**Question**: Can you review what to do when the denominator of a partial fractions problem has a repeated factor?

**Answer**: Suppose we have:

$$
\frac{x^2 + 21}{(x + 2)^2x(x + 1)}.
$$

We'll have one variable for each factor (each power) in the denominator. The setup looks like:

$$
\frac{x^2 + 21}{(x + 2)^2x(x + 1)} = \frac{A}{x + 2} + \frac{B}{(x + 2)^2} + \frac Cx + \frac{D}{x + 1}.
$$

If we instead have:

$$
\frac{x^2 + 21}{(x + 2)^3x(x + 1)},
$$

the setup will look like:

$$
\frac{x^2 + 21}{(x + 2)^3x(x + 1)} = \frac{A}{x + 2} + \frac{B}{(x + 2)^2} + \frac{E}{(x + 2)^3} + \frac Cx + \frac{D}{x + 1}.
$$

The more repeated roots there are, the harder the problem gets. The cover-up method only helps you solve for one variable for each different factor in the denominator; we can use it to solve for $C$, $D$ and $E$ but not for $A$ or $B$. To find $A$ and $B$ you'll either have to plug in values or use other algebraic tools for solving a system of equations.

**Question**: If the numerator is $x^3 + 21$, does that affect the setup?

**Answer**: The answer is almost “no”. The setup will always look like this, but if the degree of the numerator is too large you'll have something like an improper fraction and will need to use long division before you can apply the method of partial fractions.

**Question**: Will we need to know how to do reduction formulas?

**Answer**: If a reduction formula or something else out of the ordinary is required to complete an integral, you will be told what you need to do.

**Question**: In the partial fractions method, what happens if you have a quadratic in the denominator?

**Answer**: Suppose we're asked to decompose:

$$
\frac{x^2 + 21}{(x^2 + 2)^2x(x + 1)}.
$$

Our setup would look like:

$$
\frac{x^2 + 21}{(x^2 + 2)^2x(x + 1)} = \frac{A_1x + B_1}{x^2 + 2} + \frac{A_2x + B_2}{(x^2 + 2)^2} + \frac Cx + \frac{D}{x + 1}.
$$

## Clip 3: Integral of x arctan(x)

This is a slightly harder problem than any on the test, but something like this might appear on the final. How should we approach this?

**Student**: Integration by parts.

Great! Because $\tan^{-1}(x)$ is begging to be differentiated to be made simpler. So we choose:

$$
u = \tan^{-1}(x), \quad v' = x, \qquad u' = \frac{1}{1 + x^2}, \quad v = \frac{x^2}{2}.
$$

Integration by parts then gives us:

$$
\int x\tan^{-1}(x)\,dx = \frac{x^2}{2}\tan^{-1}(x) - \int \frac{x^2}{2} \cdot \frac{1}{1 + x^2}\,dx.
$$

We're not done yet! We still have to compute:

$$
-\frac12\int \frac{x^2}{1 + x^2}\,dx.
$$

What do we do now?

**Student**: Trig substitution.

Trig substitution will work, but that's not what I had in mind.

**Student**: Add and subtract one in the numerator.

That's a good idea. This is a rational expression in which the numerator and denominator have the same degree, so you could use long division to simplify the “improper fraction”. An equivalent shortcut is:

$$
\frac{x^2}{1 + x^2} = \frac{x^2 + 1 - 1}{1 + x^2} = \frac{x^2 + 1}{1 + x^2} - \frac{1}{1 + x^2} = 1 - \frac{1}{1 + x^2}.
$$

Therefore:

$$
-\frac12\int \frac{x^2}{1 + x^2}\,dx = -\frac12\int \left(1 - \frac{1}{1 + x^2}\right)dx = -\frac12x + \frac12\tan^{-1}x + C.
$$

The answer to the original question is then:

$$
\int x\tan^{-1}(x)\,dx = \frac{x^2}{2}\tan^{-1}(x) - \frac12x + \frac12\tan^{-1}x + c.
$$
