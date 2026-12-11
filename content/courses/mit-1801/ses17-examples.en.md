# Worked Example: Solving Equations with e and ln x

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

We know that the natural log function $\ln x$ is defined so that if $\ln a = b$ then $e^b = a$. The common log function $\log x$ has the property that if $\log c = d$ then $10^d = c$. It's possible to define a logarithmic function $\log_b x$ for any positive base $b$ so that $\log_b e = f$ implies $b^f = e$. In practice, we rarely see bases other than 2, 10 and $e$.

Solve for $y$:

1. $\ln(y + 1) + \ln(y - 1) = 2x + \ln x$
2. $\log(y + 1) = x^2 + \log(y - 1)$
3. $2\ln y = \ln(y + 1) + x$

Solve for $x$ (hint: put $u = e^x$, solve first for $u$):

4. $\dfrac{e^x + e^{-x}}{e^x - e^{-x}} = y$
5. $y = e^x + e^{-x}$

<details>
<summary>Solution</summary>

**1.** This equation involves natural logs. We apply the inverse $e^x$ of the function $\ln x$ to both sides to "undo" the natural logs:

$$
\begin{aligned}
e^{\ln(y + 1) + \ln(y - 1)} &= e^{2x + \ln x} \\
e^{\ln(y + 1)} \cdot e^{\ln(y - 1)} &= e^{2x} \cdot e^{\ln x} \\
(y + 1)(y - 1) &= e^{2x} \cdot x \\
y^2 - 1 &= xe^{2x} \\
y &= \pm\sqrt{xe^{2x} + 1}.
\end{aligned}
$$

We know that we cannot take the natural log of a negative number (or of 0), and our equation contains the expression $\ln(y - 1)$. Therefore, the solution $y = -\sqrt{xe^{2x} + 1}$ is not valid. Our final solution is:

$$
y = \sqrt{xe^{2x} + 1}.
$$

**2.** This equation involves the log base 10, so we apply the inverse function $10^x$ to both sides. If we wished, we could subtract $\log(y - 1)$ from both sides before doing so; the result is the same.

$$
\begin{aligned}
10^{\log(y + 1)} &= 10^{x^2 + \log(y - 1)} \\
y + 1 &= 10^{x^2} \cdot (y - 1) = 10^{x^2}y - 10^{x^2} \\
y - 10^{x^2}y &= -1 - 10^{x^2} \\
y(1 - 10^{x^2}) &= -1 - 10^{x^2} \\
y &= \frac{10^{x^2} + 1}{10^{x^2} - 1}.
\end{aligned}
$$

It's a good idea to check our work by plugging $y = \dfrac{10^{x^2} + 1}{10^{x^2} - 1}$ back into the original equation.

**3.** Once again, we apply the inverse function $e^x$ to both sides. We could use the identity $e^{2\ln y} = (e^{\ln y})^2$, or we could handle the coefficient of 2 as shown below.

$$
\begin{aligned}
\ln y^2 &= \ln(y + 1) + x \\
e^{\ln y^2} &= e^{\ln(y + 1)} \cdot e^x \\
y^2 &= (y + 1)e^x \\
y^2 - e^x y - e^x &= 0.
\end{aligned}
$$

This is a second degree polynomial in $y$; the fact that some of the coefficients are functions of $x$ should not slow us down. Applying the quadratic formula we get:

$$
y = \frac{e^x \pm \sqrt{(-e^x)^2 - 4 \cdot 1 \cdot (-e^x)}}{2 \cdot 1} = \frac{e^x \pm \sqrt{e^{2x} + 4e^x}}{2}.
$$

Our original equation is valid only for $y > 0$, and $\sqrt{e^{2x} + 4e^x} > \sqrt{e^{2x}} = e^x$, so our final answer is:

$$
y = \frac{e^x + \sqrt{e^{2x} + 4e^x}}{2}.
$$

The best way to check our work here might be to choose some simple values for $x$ and evaluate both sides of the original equation using a calculator.

**4.** We start by applying the hint, letting $u = e^x$:

$$
\begin{aligned}
\frac{u + \frac1u}{u - \frac1u} &= y \\
\frac{u^2 + 1}{u^2 - 1} &= y \qquad (\text{multiply numerator and denominator by } u) \\
u^2 + 1 &= y(u^2 - 1) \\
u^2(1 - y) &= -(y + 1) \\
u^2 &= \frac{y + 1}{y - 1}.
\end{aligned}
$$

Because $u = e^x$ is always positive,

$$
u = e^x = \sqrt{\frac{y + 1}{y - 1}}.
$$

In the previous problems the variable we wanted to solve for was the input of a logarithmic function, and we isolated it by applying the inverse of that logarithmic function (an exponential function). In this problem our variable is the input of an exponential function, and we isolate it by applying the logarithmic function with the same base:

$$
x = \ln\left(\left(\frac{y + 1}{y - 1}\right)^{1/2}\right) = \frac12\ln\left(\frac{y + 1}{y - 1}\right) = \frac12\bigl(\ln(y + 1) - \ln(y - 1)\bigr).
$$

There are many equivalent correct answers to this problem. The best answer is the one that you find easiest to use and understand.

Substituting $e^x = \sqrt{\dfrac{y + 1}{y - 1}}$ into the original equation, it is fairly easy to verify that it is correct. When checking your final answer it may be easier to substitute it into this equation than into the original one.

Note that this solution is only valid for $y > 1$. If $y < -1$, one can make the substitution $v = -x$, obtaining

$$
\frac{e^v + e^{-v}}{e^v - e^{-v}} = -y > 1.
$$

The same computation gives

$$
v = \frac12\bigl(\ln((-y) + 1) - \ln((-y) - 1)\bigr), \qquad x = -\frac12\bigl(\ln(-y + 1) - \ln(-y - 1)\bigr).
$$

**5.** Again we start with the hint $u = e^x$. We solve for $u$ by completing the square or using the quadratic formula:

$$
y = u + \frac1u \;\Longrightarrow\; yu = u^2 + 1 \;\Longrightarrow\; u^2 - yu + 1 = 0 \;\Longrightarrow\; u = \frac{y \pm \sqrt{y^2 - 4}}{2}.
$$

Now we replace $u$ with $e^x$ and finish the computation by applying the inverse function $\ln x$:

$$
e^x = \frac{y \pm \sqrt{y^2 - 4}}{2} \;\Longrightarrow\; x = \ln\left(\frac{y \pm \sqrt{y^2 - 4}}{2}\right) = \ln\left(y \pm \sqrt{y^2 - 4}\right) - \ln 2.
$$

(This requires $y \ge 2$; the minimum value of $e^x + e^{-x}$ is 2.)

</details>
