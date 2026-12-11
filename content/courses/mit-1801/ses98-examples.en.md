# Worked Example: When Does a Function Equal Its Taylor Series?

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

We have already computed Taylor series for differentiable functions, and earlier in the course we explored how to use their partial sums — the Taylor polynomials — to approximate functions. So we know that Taylor series can be very useful. But we have not yet discussed when a function equals its Taylor series. Let us do that now.

Recall that when we write an infinite series whose upper limit is “$\infty$”, we mean

$$
\sum_{n=0}^\infty a_n = \lim_{N \to \infty} \sum_{n=0}^N a_n.
$$

For the Taylor series of the function $f$, this means that the Taylor series $T_f(x)$ can be expressed as the limit, as $N \to \infty$, of the Taylor polynomials $P_N(x)$. In other words, the notation

$$
T_f(x) = \sum_{n=0}^\infty \frac{f^{(n)}(c)}{n!}(x - c)^n \quad \text{means} \quad T_f(x) = \lim_{N \to \infty} \sum_{n=0}^N \frac{f^{(n)}(c)}{n!}(x - c)^n = \lim_{N \to \infty} P_N(x),
$$

where $P_N(x)$ is the Taylor polynomial of $f(x)$ at $x = c$ of order $N$.

Thus, provided that

$$
f(x) - \lim_{N \to \infty} P_N(x) = \lim_{N \to \infty} \bigl(f(x) - P_N(x)\bigr) = 0,
$$

$f(x)$ equals $T(x)$.

For each $N$, the function $f(x) - P_N(x)$ is often called the “remainder” (what is left of $f$ after removing the $N$th Taylor polynomial), and is written $R_N(x)$. We must therefore find all values of x for which

$$
\lim_{N \to \infty} R_N(x) = 0
$$

 — that is, all $x$.

Taylor's inequality gives a very useful bound on $R_N(x)$:

**Taylor's inequality:** if on the interval $[c - d, c + d]$, for every $x$, we have $|f^{(N+1)}(x)| \le B$, then the remainder of the Taylor polynomial of $f(x)$ at $x = c$ — namely $R_N(x)$ — satisfies the inequality

$$
|R_N(x)| \le \frac{B}{(N + 1)!}|x - c|^{N+1} \qquad \text{ applied to } [c - d, c + d] \text{ in } x.
$$

If the right-hand side of Taylor's inequality tends to 0 as $N \to \infty$, the remainder must also tend to 0, and so for these values of $x$ the function equals its Taylor series.

**Problem:** Use Taylor's inequality to show that, for all real $x$, $e^x$ equals its Taylor series at 0.

<details>
<summary>Solution</summary>

We apply Taylor's inequality directly, aiming to show that the right-hand side of the inequality tends to 0 as $N \to \infty$. The $e^x$ derivative of order $(N + 1)$ is just $e^x$, which is an increasing function. So on any interval $[-d, d]$ we immediately get the bound

$$
|f^{(N+1)}(x)| \le e^d \qquad \text{ applied to } [-d, d] \text{ in } x,
$$

In particular, this bound is independent of $N$. Now take the limit of both sides of Taylor's inequality to get

$$
\lim_{N \to \infty} |R_N(x)| \le \lim_{N \to \infty} \frac{e^d}{(N + 1)!}|x|^{N+1} \qquad \text{ applied to } [-d, d] \text{ in } x.
$$

Analyze the right-hand side of this inequality:

$$
\lim_{N \to \infty} \frac{e^d}{(N + 1)!}|x|^{N+1} = e^d\lim_{N \to \infty} \frac{|x|^{N+1}}{(N + 1)!} \le e^d\lim_{N \to \infty} \frac{d^{N+1}}{(N + 1)!} = 0 \qquad \text{ applied to } [-d, d] \text{ in } x,
$$

because $(N + 1)!$ grows much faster than $d^{N+1}$.

We have shown: given **any** positive number $d$, for every $[-d, d]$ in $x$, as $N \to \infty$ we have $R_N(x) \to 0$.

Since $d$ was arbitrary, $x$ for every real number $R_N(x) \to 0$; therefore for all $x$, $e^x$ equals its Taylor series at 0. In other words,

$$
e^x = \sum_{n=0}^\infty \frac{x^n}{n!}.
$$

In particular, we have obtained a rather beautiful description of $e$:

$$
e = 1 + 1 + \frac{1}{2!} + \frac{1}{3!} + \frac{1}{4!} + \cdots,
$$

It can be used to compute approximations to $e$ accurate to arbitrarily many decimal places.

(*Translator's note: the original omits the second 1 here, writing $e = 1 + \frac{1}{2!} + \frac{1}{3!} + \cdots$; evaluating the series for $e^x$ at $x = 1$ gives $1 + 1 + \frac{1}{2!} + \cdots$, and the translation has been corrected.*)

These problems are not easy, but now that you have seen the full example for $e^x$, try to do the same thing for the Taylor series at 0 of $\sin x$ or $\cos x$. (Hint: to bound the derivatives of sine and cosine, use the fact that their range is $[-1, 1]$.)

</details>
