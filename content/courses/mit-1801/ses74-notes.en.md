# Integration by Partial Fractions

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Partial Fractions I

Today we'll learn how to integrate functions of the form:

$$
\frac{P(x)}{Q(x)}
$$

where $P(x)$ and $Q(x)$ are polynomials. Functions of this type are called **rational functions**. The technique for integrating functions of this type is called the **method of partial fractions**.

The method of partial fractions works by algebraically splitting $P(x)/Q(x)$ into pieces that are easier to integrate.

**Example**:

$$
\int \left(\frac{1}{x - 1} + \frac{3}{x + 2}\right)dx = \ln|x - 1| + 3\ln|x + 2| + c.
$$

That was an easy integral. Next we'll see how the same integral might become difficult; if we add the two fractions together we get the same problem in a more challenging form:

$$
\frac{1}{x - 1} + \frac{3}{x + 2} = \frac{1}{x - 1} \cdot \frac{x + 2}{x + 2} + \frac{3}{x + 2} \cdot \frac{x - 1}{x - 1} = \frac{(x + 2) + 3(x - 1)}{(x - 1)(x + 2)} = \frac{4x - 1}{x^2 + x - 2},
$$

$$
\int \frac{4x - 1}{x^2 + x - 2}\,dx = ?
$$

This integral is algebraically the same as the one we just computed; that was easy, this one looks harder. The method of partial fractions involves algebraically manipulating integrals like the harder one to make them easier.

## Clip 2: Introduction to the Cover-Up Method

To integrate a rational function using the partial fractions method we must algebraically break it into parts. A shortcut called the **cover-up method** will help us do this.

We've disguised the easy integral

$$
\int \left(\frac{1}{x - 1} + \frac{3}{x + 2}\right)dx
$$

as a harder one:

$$
\int \frac{4x - 1}{x^2 + x - 2}\,dx.
$$

We'll use the method of partial fractions to unwind this disguise.

1. Our first step is to write down the integrand. Then we begin to undo the damage that we did by factoring the denominator (this can be a rather difficult step):
   $$
   \frac{4x - 1}{x^2 + x - 2} = \frac{4x - 1}{(x - 1)(x + 2)}.
   $$
2. Next we "set up" some unknowns, preparing to break the rational expression into pieces whose denominators are the factors we just found:
   $$
   \frac{4x - 1}{(x - 1)(x + 2)} = \frac{A}{x - 1} + \frac{B}{x + 2}.
   $$
3. The third step is to solve for the numerators; in this example they are $A$ and $B$. Once we've completed this we've unwound the disguise.

The cover-up method makes step 3 more efficient and less clumsy.

We solve for $A$ by multiplying both sides by $x - 1$:

$$
\frac{4x - 1}{x + 2} = A + \frac{B}{x + 2}(x - 1).
$$

Notice that we didn't try to clear the denominators completely; we just cleared one factor, which was all we needed to do to get $A$ by itself.

If we plug in $x = 1$ we get:

$$
\frac{4 - 1}{1 + 2} = A + 0 \;\Longrightarrow\; A = 1.
$$

This is not a surprise — we saw at the start of the lecture that:

$$
\frac{4x - 1}{x^2 + x - 2} = \frac{1}{x - 1} + \frac{3}{x + 2}.
$$

**Question**: Why did you choose $x = 1$?

**Answer**: Because it works really fast — that's part of the cover-up method. Notice that if we'd set $x = 1$ in the original equation we'd have gotten a denominator of zero; that wouldn't have helped us at all.

What we did was multiply both sides by $x - 1$ and then immediately set $x = 1$; that's like multiplying both sides by zero! It turns out to be OK though because the equation is true except when $x = 1$, so what we're really getting is the limit as $x$ approaches 1.

Setting $x = 1$ helps us by canceling out the term with the variable $B$ in it.

We're going to learn a quicker way to do this in a second, but first let's find the value of $B$. To isolate $B$ we multiply both sides by $x + 2$:

$$
\frac{4x - 1}{(x - 1)(x + 2)} = \frac{A}{x - 1} + \frac{B}{x + 2} \;\Longrightarrow\; \frac{4x - 1}{x - 1} = \frac{A}{x - 1}(x + 2) + B.
$$

Then we plug in $x = -2$:

$$
\frac{4(-2) - 1}{(-2) - 1} = 0 + B \;\Longrightarrow\; \frac{-9}{-3} = B \;\Longrightarrow\; B = 3.
$$

We can now replace $A$ and $B$ by the values we've found to conclude that:

$$
\frac{4x - 1}{x^2 + x - 2} = \frac{1}{x - 1} + \frac{3}{x + 2}.
$$

What we've seen here is why the cover-up method works. Next we'll see how we can make it work faster.

**Question**: Can we use this method if the exponents on $x$ aren't whole numbers? Will it work on square roots?

**Answer**: This only works with polynomials, which have whole numbered powers of $x$. For example, $x^2 + x - 2$ has powers of 2, 1 and 0 in the denominator. It won't work with square roots.

## Clip 3: The Cover-Up Method

Here's how the cover-up method works in general:

1. Factor the denominator $Q(x)$;
2. Set-up (describe the target sum);
3. Cover-up (solve for unknown coefficients).

If we can go through these steps without writing down all the details of each one, the process will be much faster. It turns out that we can save a lot of time on step 3.

$$
\underbrace{\frac{4x - 1}{(x - 1)(x + 2)}}_{\text{Step 1}} = \underbrace{\frac{A}{x - 1} + \frac{B}{x + 2}}_{\text{Step 2}}
$$

In step 3 we cover up the $(x - 1)$ in the denominator of $\dfrac{4x - 1}{(x - 1)(x + 2)}$ and focus on the variable $A$ (which is being divided by $x - 1$). Plug the thing that makes $x - 1 = 0$ (i.e. $x = 1$) into the part of $\dfrac{4x - 1}{(x - 1)(x + 2)}$ that's not covered up:

$$
\frac{4x - 1}{\cancel{(x - 1)}(x + 2)} = A + \cancel{\frac{B}{x + 2}} \;\Longrightarrow\; \frac{4 \cdot 1 - 1}{1 + 2} = A.
$$

(The crossed-out parts in the formula are the parts covered up by hand.) This is equivalent to the algebra we did earlier, but much faster.

We do the same thing for $B$, plugging in the value $x = -2$ that makes the denominator associated with $B$ equal to zero:

$$
\frac{4x - 1}{(x - 1)\cancel{(x + 2)}} = \cancel{\frac{A}{x - 1}} + B \;\Longrightarrow\; \frac{4(-2) - 1}{-2 - 1} = B.
$$

In general, the cover-up method works if $Q(x)$ has distinct linear factors and the degree of the polynomial $P(x)$ is strictly less than the degree of $Q(x)$. When we have several variables in our set-up, the cover-up method is much more convenient than the step-by-step algebraic solution.

**Example**: Suppose we're given the rational expression:

$$
\frac{x^2 + 3x + 8}{(x - 1)(x - 2)(x + 5)}.
$$

The denominator is already factored, so we can skip step 1. From step 2 we get:

$$
\frac{x^2 + 3x + 8}{(x - 1)(x - 2)(x + 5)} = \frac{A}{x - 1} + \frac{B}{x - 2} + \frac{C}{x + 5}.
$$

When using this method, there will always be one term in the final sum for each linear factor in the denominator.

Next we would find the value of each variable, $A$, $B$, and $C$, using the cover-up method:

$$
\frac{x^2 + 3x + 8}{\cancel{(x - 1)}(x - 2)(x + 5)} = A + \cancel{\frac{B}{x - 2}} + \cancel{\frac{C}{x + 5}} \;\Longrightarrow\; \frac{1^2 + 3 \cdot 1 + 8}{(1 - 2)(1 + 5)} = A \;\Longrightarrow\; A = -2.
$$

($B$ and $C$ are left for you to find the same way: $B = \dfrac{18}{7}$, $C = \dfrac{3}{7}$.)
