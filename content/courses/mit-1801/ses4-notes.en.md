# Limits and Continuity

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Limits

Last class we talked about a series of secant lines approaching the "limit" of a tangent line, and about how as $\Delta x$ approaches zero, $\dfrac{\Delta y}{\Delta x}$ approaches the "limit" $y' = \dfrac{dy}{dx}$. Now we want to talk about limits more carefully; this will include some of our first steps towards our goal of being able to differentiate every function you know.

Some limits are easy to compute:

$$
\lim_{x \to 3} \frac{x^2 + x}{x + 1} = \frac{3^2 + 3}{3 + 1} = \frac{12}{4} = 3.
$$

With an easy limit, you can get a meaningful answer just by plugging in the limiting value. This is because when $x$ is close to 3, the value of the function $f(x) = \dfrac{x^2 + x}{x + 1}$ is close to $f(3)$.

Some limits are not easy to compute. For example, the definition of the derivative

$$
\lim_{x \to x_0} \frac{\Delta f}{\Delta x} = \lim_{x \to x_0} \frac{f(x_0 + \Delta x) - f(x_0)}{\Delta x}
$$

is never an easy limit, because the denominator $\Delta x = 0$ is not allowed. (The limit $x \to x_0$ is computed under the implicit assumption that $x \ne x_0$.) We'll always need to cancel $\Delta x$ before we can make sense out of the limit.

(*Translator's note: here $x$ stands for $x_0 + \Delta x$, so $x \to x_0$ means $\Delta x \to 0$.*)

Other "hard" limits would be:

$$
\lim_{x \to -1} \frac{x^2 + x}{x + 1} \qquad\text{and}\qquad \lim_{x \to \infty} \frac{x^2 + x}{x + 1}.
$$

Any limit involving infinity or division by zero is going to be harder to compute; sometimes the answer will be that there is no limit.

To complete our discussion of limits, we need just one more piece of notation — the concepts of **left-hand** and **right-hand** limits.

The limit

$$
\lim_{x \to x_0^+} f(x)
$$

is known as the **right-hand limit** and means that you should use values of $x$ that are greater than $x_0$ (to the right of $x_0$ on the number line) to compute the limit. Shown below is the graph of the function

$$
f(x) = \begin{cases} x + 1 & x > 0 \\ -x & x \le 0 \end{cases}
$$

The right-hand limit $\displaystyle\lim_{x \to 0^+} f(x)$ equals 1.

> Figure 1: The graph of $f(x)$: the line $y = -x$ for $x \le 0$ (descending from the upper left to the origin), and the line $y = x + 1$ starting from the point $(0, 1)$ for $x > 0$.

The left-hand limit

$$
\lim_{x \to x_0^-} f(x)
$$

is found by looking at values of $f(x)$ when $x$ is less than $x_0$ (to the left of $x_0$ on the number line). For this function, $\displaystyle\lim_{x \to 0^-} f(x) = 0$.

The notions of left- and right-hand limits will make things much easier for us as we discuss continuity, next.

Let's talk more about the example graphed above. To calculate $\displaystyle\lim_{x \to 0^+} f(x)$ we use only values of $x$ that are greater than 0. When $x > 0$, $f(x)$ is defined to equal $x + 1$. So we plugged $x = 0$ into the expression $x + 1$ to calculate the right-hand limit.

When calculating $\displaystyle\lim_{x \to 0^-} f(x)$ we have $x < 0$. Here $f(x)$ is defined to equal $-x$; when we plug $x = 0$ into this expression we get $\displaystyle\lim_{x \to 0^-} f(x) = 0$.

Notice that it doesn't matter that $f(0) = 0$. Our calculations would have been exactly the same if $f(0)$ were 1 or even 2.

## Clip 2: Continuity

**Definition**: A function $f$ is **continuous** at $x_0$ if $\displaystyle\lim_{x \to x_0} f(x) = f(x_0)$.

What is this definition saying? A function that's continuous at $x_0$ has the following properties:

- $\displaystyle\lim_{x \to x_0^+} f(x) = \lim_{x \to x_0^-} f(x)$; in particular, both of these one-sided limits exist.
- $f(x_0)$ is defined.
- $\displaystyle\lim_{x \to x_0^+} f(x) = \lim_{x \to x_0^-} f(x) = f(x_0)$.

This may look obvious, but remember that when you are calculating $\displaystyle\lim_{x \to x_0} f(x)$ you never allow $x$ to equal $x_0$. The value $\displaystyle\lim_{x \to x_0} f(x)$ is computed independently of, and in a different way than, the value of $f(x_0)$. If we aren't careful to make this distinction, this definition has no meaning.

The limits for which $\displaystyle\lim_{x \to x_0} f(x) = f(x_0)$ are exactly the "easy limits" we discussed earlier. The "harder" limits only happen for functions that are not continuous.

Next we'll see a tour of different types of discontinuous functions. The question of whether something is continuous or not may seem fussy, but it is something people have worried about a lot. Bob Merton, who was a professor at MIT when he did his work for the Nobel Prize in Economics, was interested in whether stock prices of various kinds are continuous from the left (past) or right (future) in a certain model. That was a serious consideration when developing a model that hedge funds now use all the time.
