# Worked Example: Graph Features

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The interactive demo **Graph Features** (see the "Interactive Demo" link at the bottom of the page) allows you to choose the coefficients of a degree three polynomial and then illustrates where the graph of that polynomial is rising (increasing), falling (decreasing), concave and convex.

Find coefficient values $a$, $b$, $c$ and $d$ for a polynomial function

$$
f(x) = ax^3 + bx^2 + cx + d
$$

whose graph is:

- concave (frown shaped) when $x > 2$;
- convex (smile shaped) when $x < 2$;
- falling when $x < 1$;
- rising when $1 < x < 3$;
- falling when $x > 3$.

Can you find two different polynomials that satisfy these requirements? Why or why not?

**Bonus**: Make up a problem similar to this one for a friend to solve.

(*Translator's note: the original problem says "convex" when $x > 2$ and "concave" when $x < 2$, following the naming used in the mathlet; in view of the other conditions and the original solution, this should be understood as concave (frown shaped) when $x > 2$ and convex (smile shaped) when $x < 2$, and the translation is phrased accordingly.*)

<details>
<summary>Solution</summary>

We could use the mathlet and trial and error to find a function that matches this description. A more efficient method employs the concept of an "antiderivative": identifying a candidate for the second derivative and then working backward to find a function that satisfies the requirements of the problem.

From the concavity requirements, we see that the graph has a point of inflection at $x = 2$. It's natural to guess $f''(x) = x - 2$. Since the graph of $f(x)$ is concave for $x > 2$, the second derivative of $f$ must be negative when $x > 2$, so we change our guess to:

$$
f''(x) = -x + 2.
$$

If $f''(x) = -x + 2$, what is $f$? For any constant $k$,

$$
f'(x) = -\frac12x^2 + 2x + k
$$

has derivative $f''$. We might consider $-\frac12x^2 + 2x$, but $f'$ must equal zero at the critical points 1 and 3. To achieve this you could compare the value of $f'(x)$ to the product $(x - 1)(x - 3)$, or plug in $x = 1$ (or $x = 3$) then solve for $k$:

$$
f'(1) = -\frac12 + 2 + k = 0 \;\Longrightarrow\; k = -\frac32.
$$

We conclude that we want:

$$
f'(x) = -\frac12x^2 + 2x - \frac32.
$$

Luckily, it's also true that $f'(x) = 0$ when $x = 3$:

$$
f'(3) = -\frac12 \cdot 9 + 2 \cdot 3 - \frac32 = -\frac92 + \frac{12}{2} - \frac32 = 0.
$$

The calculation of $f(x)$ proceeds similarly. First we find a general function whose derivative is $f'(x)$:

$$
f(x) = -\frac16x^3 + x^2 - \frac32x + d.
$$

Next we find the value of $d$. But wait! The value of $d$ will have no effect on where the graph is rising, falling, concave or convex, so $d$ can have any value. Let's use Professor Jerison's favorite number and choose $d = 0$.

We conclude that:

$$
a = -\frac16 \approx -0.16, \qquad b = 1, \qquad c = -1.5, \qquad d = 0.
$$

We could find a different polynomial satisfying these requirements by selecting a different value of $d$, a different function $f''(x)$ which is zero at $x = 2$ and negative when $x > 2$, or by multiplying all of the coefficients by any **positive** number.

(*Translator's note: the original says "any non-zero number"; multiplying by a negative number would reverse rising, falling and concavity, so only positive multipliers work.*)

Use the mathlet to check this answer; because the value of $a$ is approximate, your curve may not match the description exactly.

**Bonus**: It's relatively easy to create a new problem of this type.

First, choose any linear expression $mx + b$ to be your second derivative $f''(x)$. The point of inflection of $f(x)$ will be at $x = -\dfrac bm$, and its concavity to the left and right of $x = -\dfrac bm$ will depend on the sign of $m$.

The function $f'(x) = \dfrac m2x^2 + bx + k$ then has derivative $f''(x)$. The critical points of $f(x)$ depend on your choice of $k$; if necessary you can use the quadratic formula to find them.

Finally,

$$
f(x) = \frac m6x^3 + \frac b2x^2 + kx + d.
$$

If you can't graph your function $f$ using the mathlet, try multiplying or dividing all of its coefficients by the same positive constant.

</details>
