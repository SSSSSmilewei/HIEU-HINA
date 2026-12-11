# Worked Example: Operations on Power Series Related to Taylor Series

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

In this problem, we perform elementary operations on Taylor series — term by term differentiation and integration — to obtain new examples of power series for which we know their sum. Suppose that a function $f$ has a power series representation of the form

$$
f(x) = a_0 + a_1(x - c) + a_2(x - c)^2 + \cdots = \sum_{n=0}^\infty a_n(x - c)^n
$$

convergent on the interval $(c - R, c + R)$ for some R. The results we use in this example are:

- **Differentiation**: Given $f$ as above, the power series expansion of $f'(x)$ is obtained by differentiating each term in the expansion of $f(x)$:
  $$
  f'(x) = a_1 + 2a_2(x - c) + 3a_3(x - c)^2 + \cdots = \sum_{n=1}^\infty na_n(x - c)^{n-1}.
  $$

- **Integration**: Given $f$ as above, the power series expansion of $\displaystyle\int f(x)\,dx$ is obtained by integrating each term in the expansion of $f(x)$:
  $$
  \int f(x)\,dx = C + a_0(x - c) + \frac{a_1}{2}(x - c)^2 + \frac{a_2}{3}(x - c)^3 + \cdots = C + \sum_{n=0}^\infty \frac{a_n}{n + 1}(x - c)^{n+1},
  $$

  Here the constant $C$ depends on the choice of antiderivative of $f$.

(*Translator's note: in the original, the expansion in the differentiation formula is printed as $a_1 + a_2(x - c) + 2a_3(x - c) + \cdots$, which does not match $\sum na_n(x - c)^{n-1}$ on the right-hand side; we have corrected it in this translation.*)

**Questions**:

1. Find a power series representation for the function $f(x) = \arctan(5x)$. (Note: $\arctan x$ is the inverse function to $\tan x$.)

2. Use power series to approximate
   $$
   \int_0^1 \sin(x^2)\,dx.
   $$
   (Note: the antiderivative of $\sin(x^2)$ is not an elementary function.)

<details>
<summary>Solution</summary>

**Question 1**: We know that $\arctan x$ has a simple derivative: $\dfrac{1}{1 + x^2}$, which then has a power series representation similar to that of $\dfrac{1}{1 - x}$, where we substitute $-x^2$ for $x$. Hence:

$$
\frac{d}{dx}\arctan(5x) = \frac{5}{1 + 25x^2} = 5\sum_{n=0}^\infty (-25x^2)^n = \sum_{n=0}^\infty (-1)^n5^{2n+1}x^{2n},
$$

where the second equality above follows from the familiar geometric series representation for $\dfrac{1}{1 - x}$ (valid when $|5x| < 1$). The last equality, after straightforward algebraic simplification, presents a cleaner final form. Thus, to obtain a power series expression for $\arctan(5x)$ we may integrate this power series expression term by term. This gives:

$$
\arctan(5x) = C + 5x - \frac{5^3}{3}x^3 + \cdots = C + \sum_{n=0}^\infty (-1)^n\frac{5^{2n+1}}{2n + 1}x^{2n+1},
$$

We may solve for $C$ by comparing both sides of the equality for any value of $x$. Choosing $x = 0$, we see that $\arctan(0) = 0$, and all non-constant terms of the power series are 0, hence $C = 0$ as well.

**Question 2**: We have seen that $\sin(x)$ has a power series expansion:

$$
\sin(x) = x - \frac{x^3}{3!} + \frac{x^5}{5!} - \cdots = \sum_{n=0}^\infty (-1)^n\frac{x^{2n+1}}{(2n + 1)!}.
$$

Using a change of variable (replacing $x$ by $x^2$ in the power series above), we have the power series expansion

$$
\sin(x^2) = x^2 - \frac{x^6}{3!} + \frac{x^{10}}{5!} - \cdots = \sum_{n=0}^\infty (-1)^n\frac{x^{4n+2}}{(2n + 1)!}.
$$

Taking the indefinite integral of both sides gives a power series representation of an antiderivative of $\sin(x^2)$:

$$
\int \sin(x^2)\,dx = \frac13x^3 - \frac17\frac{x^7}{3!} + \frac{1}{11}\frac{x^{11}}{5!} - \cdots = \sum_{n=0}^\infty \frac{(-1)^n}{4n + 3}\frac{x^{4n+3}}{(2n + 1)!}.
$$

(with the constant set to 0.) Because the power series for $\sin(x)$, and hence that for $\sin(x^2)$, converges for all $x$, this power series expression holds for every real number $x$.

To approximate the definite integral we can use any number of terms of the series. For example, using only the first non-zero term gives

$$
\int_0^1 \sin(x^2)\,dx \approx \frac13x^3\Big|_{x=0}^{x=1} = \frac13.
$$

Using the first two non-zero terms gives

$$
\int_0^1 \sin(x^2)\,dx \approx \left[\frac13x^3 - \frac17\frac{x^7}{3!}\right]_{x=0}^{x=1} = \frac13 - \frac{1}{42} = \frac{13}{42}.
$$

Numerical integration on a computer algebra system gives an answer of about $0.31026\ldots$, while $\frac{13}{42} = 0.309524$. Using more terms of the power series improves the estimate.

</details>
