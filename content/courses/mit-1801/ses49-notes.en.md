# Applications of the Fundamental Theorem of Calculus

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Example of Estimation

Here's an example in which we use the estimation property of integrals: if $f(x) \le g(x)$ and $a < b$, then $\displaystyle\int_a^b f(x)\,dx \le \int_a^b g(x)\,dx$.

The example is the same as one we've already seen. We'll start with an inequality and then integrate it to reach a conclusion about the antiderivatives.

We know that $e^x \ge 1$ for $x \ge 0$; this is our starting place. We integrate this expression, then follow our noses to get the result we're expecting:

$$
\begin{aligned}
e^x &\ge 1 && (x \ge 0) \\
\int_0^b e^x\,dx &\ge \int_0^b 1\,dx && (b \ge 0) \\
e^x\Big|_0^b &\ge b && (\text{area of a rectangle with base } b \text{ and height } 1) \\
e^b - 1 &\ge b \\
e^b &\ge 1 + b && (b \ge 0).
\end{aligned}
$$

Notice that we can still compute the integral if $b < 0$, but in that case $e^b$ is not greater than or equal to 1, and so we can't use the estimation property to conclude that $e^b \ge 1 + b$.

> Figure 1: The graph of $e^x$ (black) compared with $1 + x$ and $1 + x + \frac{x^2}{2}$ (red).

Now we repeat the process starting from the conclusion:

$$
\begin{aligned}
e^x &\ge 1 + x && (x \ge 0) \\
\int_0^b e^x\,dx &\ge \int_0^b (1 + x)\,dx && (b \ge 0) \\
e^b - 1 &\ge \left(x + \frac{x^2}{2}\right)\Big|_0^b = b + \frac{b^2}{2} \\
e^b &\ge 1 + b + \frac{b^2}{2} && (b \ge 0).
\end{aligned}
$$

In this case, the conclusion is false if $b < 0$.

We can easily keep going with this, producing higher and higher degree interesting polynomial lower bounds for $e^x$. For example, if we let $b = 1$ in our final conclusion we discover that $e \ge 2\frac12$.

## Clip 2: Example: Change of Variables

**Example**: $\displaystyle\int_1^2 (x^3 + 2)^5x^2\,dx$

Before, we would have tried to handle this integral by substitution, using $u = x^3 + 2$. We're going to do the same thing here, taking into account the limits.

First we compute $du = 3x^2\,dx$. We'll be integrating $u^5$, and $\frac13du$ will replace $x^2\,dx$. All that's left to set up the integral is to figure out the new limits; this is one of the reasons we use $dx$ and $du$ — to remind ourselves which variable is involved in the integration.

Initially, $x$ is varying between 1 and 2. So $u_1 = 1^3 + 2 = 3$ and $u_2 = 2^3 + 2 = 10$. Now we can finish the problem:

$$
\int_{x=1}^{x=2} (x^3 + 2)^5x^2\,dx = \int_{u=3}^{u=10} u^5\frac{du}{3} = \frac{u^6}{18}\Big|_{u=3}^{u=10} \quad \left(\text{not } \frac{u^6}{18}\Big|_1^2\right) = \frac{1}{18}(10^6 - 3^6).
$$

## Clip 3: Substitution When u&rsquo; Changes Sign

We've been told that changing variables of integration only works if $u(x)$ is either always increasing or always decreasing on the interval of integration. Let's see what goes wrong by trying to calculate $\displaystyle\int_{-1}^1 x^2\,dx$.

We'll try plugging in $u(x) = x^2$; then we get:

$$
du = 2x\,dx, \qquad dx = \frac{1}{2x}du = \frac{1}{2\sqrt u}du, \qquad u_1 = (-1)^2 = 1, \qquad u_2 = 1^2 = 1.
$$

Thus:

$$
\int_{-1}^1 x^2\,dx = \int_1^1 u\frac{1}{2\sqrt u}\,du = 0.
$$

But we know that $\displaystyle\int_{-1}^1 x^2\,dx$ is not zero; it's the area under a parabola. Our conclusion is not true.

The reason for this is that $u'(x) = 2x$ is negative when $x < 0$ and positive when $x > 0$; the sign change causes us trouble. If we break the integral into two halves so that $u'$ has a consistent sign on each half, we'll be able to compute the integral without difficulty.

We could actually have caught this early; there is a mistake in our calculation of the expression for $dx$. In fact, when we wrote:

$$
\frac{1}{2x}du = \frac{1}{2\sqrt u}du
$$

we should have noticed that in fact:

$$
\frac{1}{2x}du = \frac{1}{\pm2\sqrt u}du.
$$

It's possible to use this formula to get the correct answer, but not recommended. Instead, just split your integral into intervals over which $u'$ is always either positive or negative.
