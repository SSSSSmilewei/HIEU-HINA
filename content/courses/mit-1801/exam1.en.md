# Exam 1: Problems and Solutions

> This page contains an exam of MIT OpenCourseWare 18.01SC together with the official solutions; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0.

**Suggested way to take it**: set aside a full 50 minutes, work through all six problems without looking at the notes as if it were the real exam, then unfold the solutions and compare.

## Problem 1

Differentiate the following functions. (Simplify where you can.)

(a) $f'(x)$, where $f(x) = \dfrac{x}{1 - x^2}$.

(b) $f'(x)$, where $f(x) = \ln(\cos x) - \dfrac12\sin^2 x$.

(c) $f^{(5)}(x)$, the fifth derivative of $f$, where $f(x) = xe^x$.

<details>
<summary>Solution</summary>

(a)

$$
f'(x) = \frac{1 \cdot (1 - x^2) - x \cdot (-2x)}{(1 - x^2)^2} = \frac{1 - x^2 + 2x^2}{(1 - x^2)^2} = \frac{1 + x^2}{(1 - x^2)^2}.
$$

(b)

$$
f'(x) = \frac{1}{\cos x}(-\sin x) - \frac12 \cdot 2\sin x\cos x = -\tan x - \sin x\cos x = -\sin x\left(\frac{1 + \cos^2 x}{\cos x}\right).
$$

(c)

$$
\begin{aligned}
f'(x) &= e^x + xe^x = 1 \cdot e^x + xe^x \\
f''(x) &= e^x + e^x + xe^x = 2 \cdot e^x + xe^x \\
f^{(3)}(x) &= 2e^x + e^x + xe^x = 3 \cdot e^x + xe^x \\
f^{(4)}(x) &= 4 \cdot e^x + xe^x \\
f^{(5)}(x) &= 5 \cdot e^x + xe^x.
\end{aligned}
$$

The pattern is: if $f^{(k)}(x) = ke^x + xe^x$, then $f^{(k+1)}(x) = ke^x + e^x + xe^x = (k + 1)e^x + xe^x$.

</details>

## Problem 2

Find the equation of the tangent line to the "astroid" implicitly defined by the equation

$$
x^{2/3} + y^{2/3} = 4
$$

at the point $(-\sqrt{27}, 1)$.

<details>
<summary>Solution</summary>

First check that the point lies on the curve: $-\sqrt{27} = -3^{3/2}$, and $(-3^{3/2})^{2/3} + 1^{2/3} = 3 + 1 = 4$.

Use implicit differentiation to find $\left.\dfrac{dy}{dx}\right|_{(-\sqrt{27}, 1)}$:

$$
\begin{aligned}
x^{2/3} + y^{2/3} &= 4 \\
\frac23x^{-1/3} + \frac23y^{-1/3}\frac{dy}{dx} &= 0 \\
\frac{dy}{dx} &= -\frac{x^{-1/3}}{y^{-1/3}} = -\frac{(-3^{3/2})^{-1/3}}{1} = 3^{-1/2} = \frac{1}{\sqrt3}.
\end{aligned}
$$

The slope of the tangent line is $\dfrac{1}{\sqrt3}$. By the point-slope form, the tangent line is

$$
y - 1 = \frac{1}{\sqrt3}(x + \sqrt{27}) \;\Longrightarrow\; y = \frac{1}{\sqrt3}x + 3 + 1 = \frac{1}{\sqrt3}x + 4.
$$

</details>

## Problem 3

A particle moves along a vertical axis; its position $y$ (meters) at time $t$ (seconds) is given by the equation

$$
y(t) = t^3 - 3t + 3, \qquad t \ge 0
$$

Find the total distance traveled by the particle during the first three seconds.

<details>
<summary>Solution</summary>

A cubic typically increases, then decreases, then increases again; to get the total distance traveled (rather than the net displacement), the trip may need to be split into pieces. So first find the local maximum and minimum of $y(t)$.

Set $y'(t) = 0$ and solve for $t$:

$$
y'(t) = 3t^2 - 3 = 3(t^2 - 1) = 0 \;\Longrightarrow\; t = \pm1.
$$

Note that $y'(t) > 0$ for $t < -1$ and $t > 1$, while $y'(t) < 0$ for $-1 < t < 1$, so the particle starts out descending and starts ascending at $t = 1$.

$$
y(0) = 3, \qquad y(1) = 1 - 3 + 3 = 1, \qquad y(3) = 27 - 9 + 3 = 21.
$$

The total distance traveled is $\underbrace{(3 - 1)}_{\text{falling}} + \underbrace{(21 - 1)}_{\text{rising}} = 22$ meters.

</details>

## Problem 4

State, in your favorite notation, the rule for differentiating the product of two differentiable functions $f$ and $g$. Then prove the product rule from the **definition** of the derivative, briefly justifying each step.

<details>
<summary>Solution</summary>

If $f$ and $g$ are differentiable functions of $x$, then

$$
(f \cdot g)'(x) = f'(x)g(x) + f(x)g'(x).
$$

Proof:

$$
\begin{aligned}
(f \cdot g)'(x) &= \lim_{h \to 0} \frac{f(x + h)g(x + h) - f(x)g(x)}{h} \\
&= \lim_{h \to 0} \frac{f(x + h)g(x + h) - f(x)g(x + h) + f(x)g(x + h) - f(x)g(x)}{h} && (\text{add and subtract } f(x)g(x + h)) \\
&= \lim_{h \to 0} \left[\frac{f(x + h)g(x + h) - f(x)g(x + h)}{h} + \frac{f(x)g(x + h) - f(x)g(x)}{h}\right] \\
&= \lim_{h \to 0} \left[\frac{f(x + h) - f(x)}{h}g(x + h) + f(x)\frac{g(x + h) - g(x)}{h}\right].
\end{aligned}
$$

Because $f$ and $g$ are differentiable, they are continuous, so $\displaystyle\lim_{h \to 0} g(x + h) = g(x)$. Therefore

$$
(f \cdot g)'(x) = f'(x)g(x) + f(x)g'(x).
$$

</details>

## Problem 5

Do there exist real numbers $a$, $b$, $c$ such that the function

$$
f(x) = \begin{cases} \tan^{-1}(x), & x \le 0 \\ ax^2 + bx + c, & 0 < x < 2 \\ x^3 - \frac14x^2 + 5, & x \ge 2 \end{cases}
$$

is differentiable (i.e., differentiable everywhere)? Explain why or why not. (Here $\tan^{-1}(x)$ denotes the inverse of the tangent function.)

<details>
<summary>Solution</summary>

First find the constraints on $a$, $b$, $c$ that make the function continuous. At $x = 0$:

$$
\tan^{-1}(0) = 0 \;\Longrightarrow\; c = 0.
$$

At $x = 2$: $2^3 - \frac14 \cdot 2^2 + 5 = 8 - 1 + 5 = 12$. So $a \cdot 2^2 + b \cdot 2 + c = 12$, i.e. $4a + 2b = 12$, so $b = 6 - 2a$.

Next, the conditions that guarantee differentiability at $x = 0$ and $x = 2$.

$$
f'(x)\Big|_{x = 2} = \left[3x^2 - \frac12x\right]_{x = 2} = 3 \cdot 4 - \frac12 \cdot 2 = 11.
$$

So we need $[2ax + b]_{x = 2} = 4a + b = 11$.

Combining with $b = 6 - 2a$ (needed for continuity), if $f$ is both differentiable and continuous then $4a + (6 - 2a) = 11$, so $a = 5/2$ and $b = 1$.

If $f$ is differentiable, then $a = 5/2$, $b = 1$, $c = 0$. We must still check that, with these values, $f$ is differentiable at $x = 0$.

At $x = 0$, the derivative of $\frac52x^2 + x$ is $5 \cdot 0 + 1 = 1$.

If you forget that the derivative of $\tan^{-1}(x)$ is $\dfrac{1}{1 + x^2}$, you can rederive it as in lecture by differentiating $\tan y = x$ implicitly. At $x = 0$, the derivative of $\tan^{-1}(x)$ is $\dfrac{1}{1 + 0} = 1$.

Conclusion: with $a = 5/2$, $b = 1$, $c = 0$, the function $f(x)$ defined above is differentiable.

</details>

## Problem 6

Suppose the function $f$ satisfies the equation $f(x + y) = f(x) + f(y) + x^2y + xy^2$ for all real numbers $x$ and $y$, and that

$$
\lim_{x \to 0} \frac{f(x)}{x} = 1.
$$

(a) Find $f(0)$.

(b) Find $f'(0)$.

(c) Find $f'(x)$.

<details>
<summary>Solution</summary>

(a) Since $\displaystyle\lim_{x \to 0} \frac{f(x)}{x} = 1$, we have $f(x) \to 0$ as $x \to 0$, so $f(0) = 0$.

(You can also set $x = y = 0$ in the equation: $f(0) = 2f(0)$, so $f(0) = 0$.)

(b)

$$
f'(0) = \lim_{h \to 0} \frac{f(0 + h) - f(0)}{h} = \lim_{h \to 0} \frac{f(h)}{h} = 1.
$$

(c)

$$
f'(x) = \lim_{h \to 0} \frac{f(x + h) - f(x)}{h} = \lim_{h \to 0} \frac{f(x) + f(h) + x^2h + xh^2 - f(x)}{h} = \lim_{h \to 0} \left[\frac{f(h)}{h} + x^2 + xh\right] = 1 + x^2.
$$

(*Translator's note: in (a), the official solution only used the limit to conclude $f(x) \to 0$; strictly speaking, this also requires $f$ to be continuous at 0. The substitution in parentheses does not need that assumption.*)

</details>
