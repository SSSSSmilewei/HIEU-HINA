# Advanced Partial Fractions

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Repeated Factors

Now that we've seen the basic method of partial fractions we need to address possible complications. The first complication we'll consider is what to do if the factors in the denominator are not distinct — i.e. if some of the factors are repeated. In order for this technique to work, the degree of the numerator must still be less than the degree of the denominator.

**Example**:

$$
\frac{x^2 + 2}{(x - 1)^2(x + 2)}.
$$

Again, step 1 has already been done for us. In the set-up, step 2, we need to add a second term for the second factor of $(x - 1)$:

$$
\frac{x^2 + 2}{(x - 1)^2(x + 2)} = \frac{A}{x - 1} + \frac{B}{(x - 1)^2} + \frac{C}{x + 2}.
$$

In general, when you have $(x - a)^n$ in the denominator you get $n$ corresponding terms in your sum; one for each of the powers $(x - a)^1, (x - a)^2, \ldots, (x - a)^n$. If the expression were:

$$
\frac{x^2 + 2}{(x - 1)^3(x + 2)},
$$

the setup would need to include another term with $(x - 1)^3$ in the denominator.

**Question**: Why does it have to be squared?

**Answer**: This is a good question; we'll use an analogy to hint at the answer. The reasoning behind the $(x - 1)^2$ term is similar to the reasoning behind place value in the decimal expansion of a number. Similarly, we could expand the fraction $\dfrac{7}{16}$ as:

$$
\frac{7}{16} = \frac02 + \frac{1}{2^2} + \frac{1}{2^3} + \frac{1}{2^4}.
$$

Because of the $2^4$ in the denominator of $\dfrac{7}{16}$, we need to use powers of 2 up to the 4th power in the denominator to represent $\dfrac{7}{16}$ in this way.

When you have repeated factors in the denominator the cover-up method still works, but it doesn't work quite as well. The cover-up method will work for the coefficients $B$ and $C$ but not for $A$.

We start by using the cover-up method to solve for $C$ (cover up $x + 2$ and the two terms without it, and plug in $x = -2$):

$$
\frac{(-2)^2 + 2}{((-2) - 1)^2} = C \;\Longrightarrow\; C = \frac69 = \frac23.
$$

The cover-up method will also work to find $B$ (cover up $(x - 1)^2$ and the terms without it, and plug in $x = 1$):

$$
\frac{1^2 + 2}{1 + 2} = B \;\Longrightarrow\; B = 1.
$$

Let's do that again the slow way to see why it worked. Multiply both sides by $(x - 1)^2$:

$$
\frac{x^2 + 2}{(x - 1)^2(x + 2)}(x - 1)^2 = \frac{A}{x - 1}(x - 1)^2 + \frac{B}{(x - 1)^2}(x - 1)^2 + \frac{C}{x + 2}(x - 1)^2,
$$

$$
\frac{x^2 + 2}{x + 2} = A(x - 1) + B + \frac{C}{x + 2}(x - 1)^2.
$$

When we set $x = 1$, every term with a multiple of $(x - 1)$ in it becomes zero, and we're left with the value of $B$.

We can't get everything to cancel so nicely to give us the value of $A$, which is divided only by a single power of $(x - 1)$. If we multiply through by just $(x - 1)$, we'll still have an $(x - 1)$ in the denominator of the $B$ term, which would cause a division by 0. If we multiply through by $(x - 1)^2$, the $A$ term cancels completely.

So we have to find another strategy to solve for $A$. Let's try plugging in Professor Jerison's favorite number, $x = 0$. (Unfortunately, if you use $x = 0$ in solving for other terms in the decomposition, you can't use it here. So far we've used $x = 1$ and $x = -2$, so it's ok to use $x = 0$.) Plugging in $x = 0$, $B = 1$ and $C = \frac23$, we get:

$$
\frac{0^2 + 2}{(0 - 1)^2(0 + 2)} = \frac{A}{0 - 1} + \frac{1}{(0 - 1)^2} + \frac{2/3}{0 + 2} \;\Longrightarrow\; \frac22 = \frac{A}{-1} + \frac11 + \frac{2/3}{2} \;\Longrightarrow\; 1 = -A + 1 + \frac13 \;\Longrightarrow\; A = \frac13.
$$

This is a lot of algebra, but if we're careful and thorough we get the right answer, and our rational expression becomes easy to integrate.

**Question**: If $x = 0$ has already been used, what should we do?

**Answer**: Pick something else, like $x = 1$.

**Question**: If you had more powers, would you have more variables?

**Answer**: Yes. As the degree of the denominator goes up, the number of variables goes up.

**Question**: How would you solve it if you had two unknowns?

**Answer**: When we plug in $x = 0$ (or whatever), we'll get an equation in however many unknowns are left. There are methods of solving systems of equations for those variables which we'll learn more about later.

## Clip 2: Quadratic Factors

Our next example is one step more complicated. The degree of the numerator is still less than the degree of the denominator, but the denominator $Q$ will have a quadratic factor:

$$
\frac{x^2}{(x - 1)(x^2 + 1)}.
$$

Notice that there's nothing more you can do to factor the denominator.¹

The set-up for this example looks like:

$$
\frac{x^2}{(x - 1)(x^2 + 1)} = \frac{A}{x - 1} + \frac{Bx + C}{x^2 + 1}.
$$

The difference is that the numerator corresponding to the factor $(x^2 + 1)$ is linear, not constant; in general it will be a polynomial with degree one less than that factor.

(*Translator's note: the original says “one less than the degree of the numerator” here; from the context it should be “one less than the degree of the corresponding factor (in the denominator)”, and the translation corrects this.*)

We can still use the cover-up method to solve for $A$ (cover up $x - 1$ and plug in $x = 1$):

$$
\frac{1^2}{1^2 + 1} = A \;\Longrightarrow\; A = \frac12.
$$

It turns out that the best way to solve for $B$ and $C$ is the “slow way”: clear the denominators completely by multiplying both sides by $(x - 1)(x^2 + 1)$:

$$
\begin{aligned}
\frac{x^2}{(x - 1)(x^2 + 1)}\bigl((x - 1)(x^2 + 1)\bigr) &= \left(\frac{A}{x - 1} + \frac{Bx + C}{x^2 + 1}\right)\bigl((x - 1)(x^2 + 1)\bigr), \\
x^2 &= A(x^2 + 1) + (Bx + C)(x - 1) \\
&= Ax^2 + A + Bx^2 + Cx - Bx - C \\
&= (A + B)x^2 + (C - B)x + (A - C).
\end{aligned}
$$

The coefficient of $x^2$ on the left hand side is 1. On the right hand side, the coefficient of $x^2$ is $A + B$. We know that $A = \frac12$, so we get:

$$
1 = A + B = \frac12 + B \;\Longrightarrow\; B = \frac12.
$$

The constant term on the left hand side is 0. On the right hand side, the constant term is $A - C = \frac12 - C$. We conclude that:

$$
C = \frac12.
$$

> ¹ If you use complex numbers you can further factor the denominator and again use the cover-up method; in fact, this method was originally intended to be used with complex numbers. This technique was first used by Heaviside in his work with Laplace transforms and solving differential equations, but it also turns out to be very useful for integration.

**Question**: Why didn't you use the coefficient of $x^1$?

**Answer**: It turns out that I didn't need it. From experience, I know that the highest and lowest degree terms of the product will be the easiest terms to work with. The middle terms usually involve more arithmetic, and I avoid them when possible.

**Question**: Could you just set $x = 0$?

**Answer**: Absolutely. That's equivalent to equating the coefficients of the constant term. “Plugging in numbers” is an alternate method of solving these equations, but you still want to avoid plugging in the same number twice.

**Question**: What if we had $x^3 + 1$ in the denominator in place of $x^2 + 1$?

**Answer**: If there's an $x^3 + 1$ in the denominator, we haven't fully factored the denominator; we're back to step 1. This method of simplifying rational expressions doesn't work if we don't factor the denominator in the first step. Steps 1 and 2 would become:

$$
\frac{x^2}{(x - 1)(x^3 + 1)} = \frac{x^2}{(x - 1)(x + 1)(x^2 - x + 1)} = \frac{A}{x - 1} + \frac{B}{x + 1} + \frac{Cx + D}{x^2 - x + 1}.
$$

**Question**: If the degree of the numerator equals the degree of the denominator, none of this works?

**Answer**: It definitely doesn't work. We're going to have to do something totally different to handle that case (see the long division in the next clip).

Remember that the point of all this work was to make it possible to compute an integral:

$$
\int \frac{x^2}{(x - 1)(x^2 + 1)}\,dx = \int \left(\frac{A}{x - 1} + \frac{Bx + C}{x^2 + 1}\right)dx = \int \left(\frac{\frac12}{x - 1} + \frac{\frac12x + \frac12}{x^2 + 1}\right)dx = \int \frac{\frac12}{x - 1}\,dx + \int \frac{\frac12x}{x^2 + 1}\,dx + \int \frac{\frac12}{x^2 + 1}\,dx.
$$

We've split the integral of the rational expression into three simpler integrals. The first is easy to solve by substituting $u = x - 1$, the second can be solved by “advanced guessing” or by substituting $v = x^2 + 1$. The last one can be solved by trigonometric substitution or by remembering the antiderivative of $\dfrac{1}{x^2 + 1}$:

$$
\int \frac{x^2}{(x - 1)(x^2 + 1)}\,dx = \frac12\ln|x - 1| + \frac14\ln(x^2 + 1) + \frac12\tan^{-1}x + c.
$$

## Clip 3: Long Division

When you're integrating a rational expression $\dfrac{P(x)}{Q(x)}$, what happens if the degree of $P$ is greater than or equal to the degree of $Q$? We can think of this as an improper fraction, similar to fractions like $\dfrac54$ and $\dfrac83$.

**Example**:

$$
\frac{x^3}{(x - 1)(x + 2)}.
$$

The numerator has degree 3 and the denominator has degree 2; our usual method is not going to work here.

The first step to simplifying this turns out to be to reverse our usual step 1; we don't want the denominator factored, we want it expanded, i.e. multiplied out:

$$
\frac{x^3}{(x - 1)(x + 2)} = \frac{x^3}{x^2 + x - 2}.
$$

Our next step is to use long division to convert an improper fraction into a proper fraction:

$$
\begin{array}{r}
x - 1 \phantom{{}+ 0x - 0} \\
x^2 + x - 2\;\overline{)\;x^3 \phantom{{}- x^2 + 2x}} \\
\underline{-(x^3 + x^2 - 2x)} \\
-x^2 + 2x \\
\underline{-(-x^2 - x + 2)} \\
3x - 2
\end{array}
$$

You may recall from grade school that $x - 1$ is called the **quotient** and $3x - 2$ is called the **remainder**. We use this result to rewrite our rational expression as follows:

$$
\frac{x^3}{(x - 1)(x + 2)} = \underbrace{x - 1}_{\text{easy part}} + \underbrace{\frac{3x - 2}{x^2 + x - 2}}_{\text{by the cover-up method}}.
$$

We could now find the integral of this rational expression if we wished to.

## Clip 4: Partial Fractions – Big Example

We've seen how to do partial fractions in several special cases; now we'll do a big example so that you can see how all these cases fit together.

Remember that partial fractions is a method for breaking up rational expressions into integrable pieces. The good news is, it always works. The bad news is that it can take a lot of time to make it work.

- **Step 0 Long Division:**
  $$
  \frac{P(x)}{Q(x)} = \text{quotient} + \frac{R(x)}{Q(x)}.
  $$
  By completing this step you split your rational function into an easy to integrate quotient and a rational function for which the degree of the denominator is greater than the degree of the numerator.
- **Step 1 Factor the denominator $Q(x)$.** For example, suppose our remainder term looks like
  $$
  \frac{R(x)}{(x + 2)^4(x^2 + 2x + 3)(x^2 + 4)^3},
  $$
  where the degree of $R(x)$ is less than 12. Polynomials can be extremely difficult to factor; we may need a machine to do this. This can be the hardest step in this method.

  If we expand the denominator in the example we get something like:
  $$
  x^{12} + 10x^{11} + 55x^{10} + 224x^9 + 716x^8 + 1856x^7 + 4000x^6 + 7168x^5 + 10624x^4 + 12800x^3 + 12032x^2 + 8192x + 3072.
  $$
  Factoring this polynomial by hand would be unpleasant.
- **Step 2 Set-up:**
  $$
  \begin{aligned}
  \frac{R(x)}{(x + 2)^4(x^2 + 2x + 3)(x^2 + 4)^3} = {}&\frac{A_1}{x + 2} + \frac{A_2}{(x + 2)^2} + \frac{A_3}{(x + 2)^3} + \frac{A_4}{(x + 2)^4} + \frac{B_0x + C_0}{x^2 + 2x + 3} \\
  &+ \frac{B_1x + C_1}{x^2 + 4} + \frac{B_2x + C_2}{(x^2 + 4)^2} + \frac{B_3x + C_3}{(x^2 + 4)^3}.
  \end{aligned}
  $$
  Note that repeated quadratic factors in the denominator are treated very much the same way as repeated linear factors. There's one term for each power of the repeated factor, and the degree of the numerator is the same in each term.

  There are 12 unknowns in this equation; that's not a coincidence. The degree of the denominator is 12. The numerator $R(x)$ can have at most 12 coefficients $a_0, a_1, \ldots, a_{11}$; i.e. the number of degrees of freedom of a polynomial of degree 11 is 12.

  This is a very complicated system of equations: twelve equations for twelve unknowns. Machines handle this very well, but human beings have a little trouble.
- **Step 3 Cover-up.** We can use the cover-up method to solve for $A_4$. That reduces the problem to eleven equations in eleven unknowns.

**Question**: I see that there are twelve unknowns, but isn't it just one big equation?

**Answer**: If you multiply both sides by $Q(x)$ it becomes a polynomial equation. On one side you have the known polynomial:

$$
R(x) = a_{11}x^{11} + a_{10}x^{10} + \cdots
$$

On the other side of the equation you'll have a polynomial whose coefficients are linear combinations of the unknowns:

$$
A_1(x + 2)^3(x^2 + 2x + 3)(x^2 + 4)^3 + A_2(\cdots) + \cdots
$$

When you set the coefficients on both sides equal to each other you get 12 equations in 12 unknowns.

**Question**: Should I write down all this stuff?

**Answer**: That's a good question! You'll notice that Professor Jerison didn't write it down. It's pages long. You're a human being, not a machine; don't try this at home.

Remember that once we've decomposed $\dfrac{P(x)}{Q(x)}$ into simpler fractions we still need to integrate it. The quotient and the fractions of the form $\dfrac{A_i}{(x + 2)^i}$ are easy to integrate. However, we'll also need to compute something like:

$$
\int \frac{x}{(x^2 + 4)^3}\,dx = -\frac14(x^2 + 4)^{-2} + c,
$$

using advanced guessing or substitution of $u = x^2 + 4$. To calculate something like:

$$
\int \frac{dx}{(x^2 + 4)^3},
$$

we'd need to use the trig substitution $x = 2\tan u$, $dx = 2\sec^2u\,du$:

$$
\int \frac{dx}{(x^2 + 4)^3} = \int \frac{2\sec^2u\,du}{(4\sec^2u)^3} = \frac{1}{32}\int \cos^4u\,du = \frac{1}{32}\int \left(\frac{1 + \cos(2u)}{2}\right)^2du = \cdots
$$

When calculating:

$$
\int \frac{dx}{x^2 + 2x + 3} = \int \frac{dx}{(x + 1)^2 + 2}
$$

we'll have to complete the square and then use a trig substitution to get something like:

$$
\frac{1}{\sqrt2}\tan^{-1}\left(\frac{x + 1}{\sqrt2}\right) + c.
$$

(*Translator's note: the original prints $\frac{x + 2}{\sqrt2}$ here; by the result of completing the square it should be $\frac{x + 1}{\sqrt2}$, and the translation corrects this.*)

In addition, the integral of:

$$
\int \frac{x}{x^2 + 2x + 3}\,dx
$$

is an expression involving $\ln(x^2 + 2x + 3)$. In theory, we know how to do each of these twelve integrals. In practice it will take a long time.

There's no easier method. The method we use to compute these integrals is going to be at least as complicated as the results, and we've seen that the results can get very complicated. But this method always works, and there are computer programs that can do these calculations for us.
