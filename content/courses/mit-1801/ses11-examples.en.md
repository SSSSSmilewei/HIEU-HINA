# Worked Example: Do We Need the Quotient Rule?

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The quotient rule can be difficult to memorize, and some students are more comfortable with negative exponents than they are with fractions. In this exercise we learn how we can use the chain and product rules together in place of the quotient rule.

a) Use the quotient rule to find the derivative of $\dfrac{x^3}{x + 1}$.

b) Use the product and chain rules to find the derivative of $x^3 \cdot (x + 1)^{-1}$. Note that $x^3 \cdot (x + 1)^{-1} = \dfrac{x^3}{x + 1}$.

c) Use the chain and product rules (and not the quotient rule) to show that the derivative of $u(x)(v(x))^{-1}$ equals $\dfrac{u'(x)v(x) - u(x)v'(x)}{(v(x))^2}$.

<details>
<summary>Solution</summary>

**a)** The quotient rule tells us that

$$
\left(\frac{u(x)}{v(x)}\right)' = \frac{u'(x)v(x) - u(x)v'(x)}{(v(x))^2}.
$$

Here $u(x) = x^3$, $u'(x) = 3x^2$, $v(x) = x + 1$, $v'(x) = 1$. Therefore,

$$
\left(\frac{x^3}{x + 1}\right)' = \frac{3x^2(x + 1) - x^3 \cdot 1}{(x + 1)^2} = \frac{3x^3 + 3x^2 - x^3}{(x + 1)^2} = \frac{2x^3 + 3x^2}{(x + 1)^2}.
$$

**b)** The product rule tells us that $(u(x) \cdot v(x))' = u'(x)v(x) + u(x)v'(x)$. Once again $u(x) = x^3$ and $u'(x) = 3x^2$, but now $v(x) = (x + 1)^{-1}$. We apply the chain rule to find $v'(x) = -1 \cdot (x + 1)^{-2} \cdot 1 = -(x + 1)^{-2}$.

Now we can apply the product rule to find that:

$$
\bigl(x^3 \cdot (x + 1)^{-1}\bigr)' = 3x^2(x + 1)^{-1} + x^3\bigl(-(x + 1)^{-2}\bigr) = 3x^2(x + 1)^{-1} - x^3(x + 1)^{-2}.
$$

Although $x^3 \cdot (x + 1)^{-1} = \dfrac{x^3}{x + 1}$, the derivatives of the two expressions look very different. In fact, they are algebraically equivalent; different-looking but equivalent answers are a common occurrence in calculus. We can show the equivalence of the two answers by applying some basic algebra:

$$
\begin{aligned}
3x^2(x + 1)^{-1} - x^3(x + 1)^{-2} &= 3x^2(x + 1)^{-2}(x + 1) - x^3(x + 1)^{-2} && (\text{factor out } (x + 1)^{-2}) \\
&= \bigl(3x^2(x + 1) - x^3\bigr)(x + 1)^{-2} && (\text{factor out } (x + 1)^{-2}) \\
&= \frac{3x^2(x + 1) - x^3}{(x + 1)^2} = \frac{2x^3 + 3x^2}{(x + 1)^2} && (\text{remove negative exponents}).
\end{aligned}
$$

**c)** We can use the previous solution as an outline for this one. Here $u(x) = f(x)$, $u'(x) = f'(x)$, $v(x) = (g(x))^{-1}$, and by the chain rule $v'(x) = -(g(x))^{-2}g'(x)$. Hence,

$$
\begin{aligned}
\bigl(f(x)(g(x))^{-1}\bigr)' &= f'(x)(g(x))^{-1} + f(x)\bigl(-(g(x))^{-2}g'(x)\bigr) \\
&= f'(x)(g(x))^{-1} - f(x)(g(x))^{-2}g'(x) \\
&= f'(x)(g(x))^{-2}g(x) - f(x)g'(x)(g(x))^{-2} \\
&= \bigl[f'(x)g(x) - f(x)g'(x)\bigr](g(x))^{-2} \\
&= \frac{f'(x)g(x) - f(x)g'(x)}{(g(x))^2}.
\end{aligned}
$$

Note that if time permits, you can use this alternate method of differentiation to check your work on problems involving the chain rule.

</details>
