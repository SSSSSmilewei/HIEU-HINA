# Problem Set 1: Differentiation (Part I)

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part A of Unit 1 (Sessions 1–12).

## 1A. Graphing

**1A-1 b)** By completing the square, sketch the graph of $y = 3x^2 + 6x + 2$ using shifts and stretches.

**1A-2 b)** Sketch the graph of $y = \dfrac{2}{(x - 1)^2}$ using shifts and stretches.

<details>
<summary>Solution</summary>

1A-1 b) $y = 3(x^2 + 2x) + 2 = 3(x + 1)^2 - 1$: stretch the parabola $y = x^2$ vertically by a factor of 3, then shift it left by 1 and down by 1; the vertex is at $(-1, -1)$.

1A-2 b) Stretch $y = \dfrac{1}{x^2}$ vertically by a factor of 2, then shift it right by 1: the graph goes up to infinity on both sides of $x = 1$, tends to 0 as $x$ moves away from 1, and passes through $(0, 2)$ and $(2, 2)$. (The figures of the original can be found in the solutions PDF.)

</details>

**1A-3** Decide which of the following functions are even, which are odd, and which are neither:

a) $\dfrac{x^3 + 3x}{1 - x^4}$   b) $\sin^2 x$   e) $J_0(x^2)$, where $J_0(x)$ is a function you have never heard of

<details>
<summary>Solution</summary>

a) $f(-x) = \dfrac{(-x)^3 - 3x}{1 - (-x)^4} = \dfrac{-x^3 - 3x}{1 - x^4} = -f(x)$, so it is odd.

b) $(\sin(-x))^2 = (\sin x)^2$, so it is even.

e) $J_0((-x)^2) = J_0(x^2)$, so it is even.

</details>

**1A-6 b)** Write $\sin x - \cos x$ in the form $A\sin(x + c)$.

**1A-7 b)** Find the period, amplitude and phase angle of $-4\cos(x + \pi/2)$, and use them to sketch its graph.

<details>
<summary>Solution</summary>

1A-6 b) $\sqrt2\sin\left(x - \dfrac{\pi}{4}\right)$. ($A = \sqrt{1^2 + 1^2} = \sqrt2$; expanding gives $\sqrt2\sin(x - \pi/4) = \sin x - \cos x$.)

1A-7 b) $-4\cos\left(x + \dfrac{\pi}{2}\right) = 4\sin x$: amplitude 4, period $2\pi$, phase angle 0.

</details>

## 1B. Velocity and Rates of Change

**1B-1** A test tube is knocked off of a tower on top of the Green building. (For the sake of this experiment, assume that the tower is 400 feet above the ground, and that all the air in the vicinity of the building has been pumped out to eliminate air resistance.) The test tube falls $16t^2$ feet in $t$ seconds. Calculate:

a) its average speed during the first two seconds of the fall;

b) its average speed during the last two seconds;

c) its instantaneous speed as it hits the ground.

<details>
<summary>Solution</summary>

a) Let $h$ be the height of the test tube, $h = 400 - 16t^2$.

$$
\text{average velocity} = \frac{h(2) - h(0)}{2} = \frac{(400 - 16 \cdot 2^2) - 400}{2} = -32 \text{ ft/s}.
$$

(The negative sign means the test tube is falling. The whole problem can also be done with the function $s(t) = 16t^2$ — distance measured downward from the top — in which case all the speeds are positive.)
b) Solving $h(t) = 0$ (or $s(t) = 400$) gives the landing time $t = 5$. So the average speed over the last two seconds is

$$
\frac{h(5) - h(3)}{2} = \frac{0 - (400 - 16 \cdot 3^2)}{2} = -128 \text{ ft/s}.
$$

c)

$$
\frac{h(t) - h(5)}{t - 5} = \frac{400 - 16t^2 - 0}{t - 5} = \frac{16(5 - t)(5 + t)}{t - 5} = -16(5 + t) \to -160 \text{ ft/s}\quad(t \to 5).
$$

</details>

## 1C. Slope and Derivative

**1C-1 a)** Using the definition of the derivative as a limit of difference quotients, calculate the rate of change of the area of a disk with respect to its radius. (The answer should be the circumference of the circle.)

<details>
<summary>Solution</summary>

$$
\frac{\pi(r + h)^2 - \pi r^2}{h} = \frac{\pi(r^2 + 2rh + h^2) - \pi r^2}{h} = \frac{\pi(2rh + h^2)}{h} = \pi(2r + h) \to 2\pi r \quad (h \to 0).
$$

</details>

**1C-2** Let $f(x) = (x - a)g(x)$. Assuming that $g$ is continuous, use the definition of the derivative to show that $f'(a) = g(a)$.

<details>
<summary>Solution</summary>

$$
\frac{f(x) - f(a)}{x - a} = \frac{(x - a)g(x) - 0}{x - a} = g(x) \to g(a) \quad (x \to a).
$$

</details>

**1C-3** Calculate the derivatives of the following functions directly from the definition.

a) $f(x) = \dfrac{1}{2x + 1}$   b) $f(x) = 2x^2 + 5x + 4$

e) For (a) and (b), find the points at which the slope is $+1$, $-1$, or $0$.

<details>
<summary>Solution</summary>

a)

$$
\frac1h\left[\frac{1}{2(x + h) + 1} - \frac{1}{2x + 1}\right] = \frac1h\left[\frac{2x + 1 - (2(x + h) + 1)}{(2(x + h) + 1)(2x + 1)}\right] = \frac{-2}{(2(x + h) + 1)(2x + 1)} \to \frac{-2}{(2x + 1)^2} \quad (h \to 0).
$$

b)

$$
\frac{2(x + h)^2 + 5(x + h) + 4 - (2x^2 + 5x + 4)}{h} = \frac{4xh + 2h^2 + 5h}{h} = 4x + 2h + 5 \to 4x + 5 \quad (h \to 0).
$$

e) For (a), $-2/(2x + 1)^2 < 0$, so there are no points where the slope is 1 or 0. For slope $-1$,

$$
\frac{-2}{(2x + 1)^2} = -1 \Rightarrow (2x + 1)^2 = 2 \Rightarrow 2x + 1 = \pm\sqrt2 \Rightarrow x = -\frac12 \pm \frac{\sqrt2}{2}.
$$

For (b), the slope is 0 at $x = -5/4$, it is 1 at $x = -1$, and it is $-1$ at $x = -3/2$.

</details>

**1C-4** Write the equations of the tangent lines to the following functions:

a) $f(x) = \dfrac{1}{2x + 1}$, at the point where $x = 1$   b) $f(x) = 2x^2 + 5x + 4$, at the point where $x = a$

<details>
<summary>Solution</summary>

Using 1C-3:
a) $f'(1) = -2/9$ and $f(1) = 1/3$, so $y = -\dfrac29(x - 1) + \dfrac13 = \dfrac{-2x + 5}{9}$.

b) $f(a) = 2a^2 + 5a + 4$ and $f'(a) = 4a + 5$, so

$$
y = (4a + 5)(x - a) + 2a^2 + 5a + 4 = (4a + 5)x - 2a^2 + 4.
$$

</details>

**1C-5** Find all the tangent lines to the graph of $y = 1 + (x - 1)^2$ which pass through the origin.

<details>
<summary>Solution</summary>

**Method 1**: $y'(x) = 2(x - 1)$, so the tangent line through $(a, 1 + (a - 1)^2)$ is

$$
y = 2(a - 1)(x - a) + 1 + (a - 1)^2.
$$

To see whether the origin lies on this line, substitute $x = 0$ and $y = 0$, which gives an equation for $a$:

$$
0 = 2(a - 1)(-a) + 1 + (a - 1)^2 = -2a^2 + 2a + 1 + a^2 - 2a + 1 = -a^2 + 2.
$$

So $a = \pm\sqrt2$, and the two tangent lines passing through the origin are

$$
y = 2(\sqrt2 - 1)x \qquad\text{and}\qquad y = -2(\sqrt2 + 1)x.
$$

(Since these are lines through the origin, the constant term must cancel: a good way to check the algebra!)

**Method 2**: Look for tangent lines of the form $y = mx$. Suppose that $y = mx$ meets $y = 1 + (x - 1)^2$ at $x = a$; then $ma = 1 + (a - 1)^2$. We also need the slope $y'(a) = 2(a - 1)$ to equal $m$, so $m = 2(a - 1)$. Substituting for $m$ gives

$$
2(a - 1)a = 1 + (a - 1)^2.
$$

This is the same equation as in Method 1: $a^2 - 2 = 0$, so $a = \pm\sqrt2$ and $m = 2(\pm\sqrt2 - 1)$, giving the same two tangent lines.

</details>

**1C-6 a), b)** Directly underneath the graph of each of the following functions, sketch the graph of its derivative: a) a semicircle; b) a parabola. It will help to know that the derivative of an odd function is even, and the derivative of an even function is odd (see 1F-6). (The original problem also has parts c)–e) with three functions given by pictures; see the problems PDF.)

<details>
<summary>Solution (ours; the official solutions do not include this problem)</summary>

a) The upper semicircle $y = \sqrt{1 - x^2}$ is even, with a horizontal tangent at $x = 0$, falling more and more steeply to the right and rising more and more steeply to the left. So the derivative is odd: $y' = \dfrac{-x}{\sqrt{1 - x^2}}$, which is 0 at $x = 0$, tends to $-\infty$ as $x \to 1^-$, and tends to $+\infty$ as $x \to -1^+$.

b) The derivative $y' = 2ax + b$ of the parabola $y = ax^2 + bx + c$ is a straight line, crossing the $x$-axis at the horizontal coordinate of the parabola's vertex.

</details>

## 1D. Limits and Continuity

**1D-1** Calculate the following limits, if they exist. If one does not exist, say whether it is $+\infty$, $-\infty$, or undefined.

a) $\displaystyle\lim_{x \to 0} \frac{4}{x - 1}$   c) $\displaystyle\lim_{x \to -2} \frac{4x^2}{x + 2}$   d) $\displaystyle\lim_{x \to 2^+} \frac{4x^2}{2 - x}$

f) $\displaystyle\lim_{x \to \infty} \frac{4x^2}{x - 2}$   g) $\displaystyle\lim_{x \to \infty} \left(\frac{4x^2}{x - 2} - 4x\right)$

<details>
<summary>Solution</summary>

a) $-4$

c) Undefined (both $\pm\infty$ are possible)

d) Note that when $x > 2$, $2 - x$ is negative, so the limit is $-\infty$.

f) $\dfrac{4x^2}{x - 2} = \dfrac{4x}{1 - (2/x)} \to \dfrac{\infty}{1} = \infty$ (as $x \to \infty$).

g) $\dfrac{4x^2}{x - 2} - 4x = \dfrac{4x^2 - 4x(x - 2)}{x - 2} = \dfrac{8x}{x - 2} = \dfrac{8}{1 - (2/x)} \to 8$ (as $x \to \infty$).

</details>

**1D-3** Find the discontinuities of the following functions and say what type each is:

a) $\dfrac{x - 2}{x^2 - 4}$   c) $\dfrac{x^4}{x^3}$   d) $f(x) = \begin{cases} x + a, & x > 0 \\ a - x, & x < 0 \end{cases}$   e) the derivative $f'(x)$ of $f(x)$ in d)

<details>
<summary>Solution</summary>

a) $x = 2$ is a removable discontinuity, and $x = -2$ is an infinite discontinuity.

c) $x = 0$ is a removable discontinuity.

d) $x = 0$ is a removable discontinuity.

e) $x = 0$ is a jump discontinuity.

</details>

**1D-6 a)** Find all values of the constants $b$ and $f(x) = \begin{cases} x^2 + 4x + 1, & x \ge 0; \\ ax + b, & x < 0 \end{cases}$ for which the function $a$ is differentiable.

<details>
<summary>Solution</summary>

$f(0) = 0^2 + 4 \cdot 0 + 1 = 1$. Make the function values agree: $f(0^-) = \displaystyle\lim_{x \to 0^-} (ax + b) = b$, so continuity requires $b = 1$.

Now make the slopes agree: $f'(0^+) = \displaystyle\lim_{x \to 0^+} (2x + 4) = 4$, while $f'(0^-) = a$. Since $f'(0)$ exists, we need $a = 4$.

</details>

**1D-8 a)** Find the values of the constants $b$ and $f(x) = \begin{cases} ax + b, & x > 0; \\ \sin 2x, & x \le 0 \end{cases}$ for which the function $a$ is continuous but not differentiable.

<details>
<summary>Solution</summary>

$f(0) = \sin(2 \cdot 0) = 0$, and $f(0^+) = \displaystyle\lim_{x \to 0^+} (ax + b) = b$. So continuity requires $b = 0$. The slopes on the two sides are

$$
f'(0^-) = \lim_{x \to 0^-} 2\cos(2x) = 2, \qquad f'(0^+) = a.
$$

So to make $f$ non-differentiable, we need $a \ne 2$.

</details>

## 1E. Differentiation Formulas: Polynomials, Products, Quotients

**1E-1** Differentiate the following polynomials: a) $x^{10} + 3x^5 + 2x^3 + 4$   c) $x/2 + \pi$

**1E-2 b)** Antidifferentiate the polynomial $x^6 + 5x^5 + 4x^3$.

<details>
<summary>Solution</summary>

1E-1 a) $10x^9 + 15x^4 + 6x^2$; c) $1/2$.

1E-2 b) $\dfrac{x^7}{7} + \dfrac56x^6 + x^4 + c$ (with $c$ an arbitrary constant).

</details>

**1E-3** Find the points $y = x^3 + x^2 - x + 2$ on the graph of $(x, y)$ at which the tangent line is horizontal.

<details>
<summary>Solution</summary>

$y' = 3x^2 + 2x - 1 = 0 \Rightarrow (3x - 1)(x + 1) = 0$. So $x = 1/3$ or $x = -1$, and the corresponding points are $(1/3, 49/27)$ and $(-1, 3)$.

</details>

**1E-4 b)** Find all values of $a$ and $b$ for which the function $f(x) = \begin{cases} ax^2 + bx + 4, & x \le 1; \\ 5x^5 + 3x^4 + 7x^2 + 8x + 4, & x > 1 \end{cases}$ is differentiable.

<details>
<summary>Solution</summary>

$f(1) = a + b + 4$ and $f(1^+) = 5 + 3 + 7 + 8 + 4 = 27$, so continuity requires $a + b = 23$.

$f'(1^-) = \displaystyle\lim_{x \to 1^-} (2ax + b) = 2a + b$; $f'(1^+) = \displaystyle\lim_{x \to 1^+} (25x^4 + 12x^3 + 14x + 8) = 59$. So differentiability requires $2a + b = 59$.

Subtracting the first equation gives $a = 59 - 23 = 36$, and therefore $b = -13$.

</details>

**1E-5** Differentiate the following rational functions: a) $\dfrac{x}{1 + x}$   c) $\dfrac{x + 2}{x^2 - 1}$

<details>
<summary>Solution</summary>

a) $\dfrac{1}{(1 + x)^2}$   c) $\dfrac{-x^2 - 4x - 1}{(x^2 - 1)^2}$

</details>

## 1F. Chain Rule, Implicit Differentiation

**1F-1** Differentiate the following functions:

a) $(x^2 + 2)^2$ (two ways)

b) $(x^2 + 2)^{100}$. Which of the two methods in (a) do you prefer?

<details>
<summary>Solution</summary>

a) Let $u = x^2 + 2$; then

$$
\frac{d}{dx}u^2 = \frac{du}{dx}\frac{d}{du}u^2 = (2x)(2u) = 4x(x^2 + 2) = 4x^3 + 8x.
$$

The other way:

$$
\frac{d}{dx}(x^2 + 2)^2 = \frac{d}{dx}(x^4 + 4x^2 + 4) = 4x^3 + 8x.
$$

b) Let $u = x^2 + 2$; then $\dfrac{d}{dx}u^{100} = \dfrac{du}{dx}\dfrac{d}{du}u^{100} = (2x)(100u^{99}) = 200x(x^2 + 2)^{99}$. (Expanding the 100th power is clearly out of the question, so the chain rule is far better.)

</details>

**1F-2** Differentiate $x^{10}(x^2 + 1)^{10}$.

<details>
<summary>Solution</summary>

Using the product rule and the chain rule:

$$
10x^9(x^2 + 1)^{10} + x^{10}\bigl[10(x^2 + 1)^9(2x)\bigr] = 10(3x^2 + 1)x^9(x^2 + 1)^9.
$$

</details>

**1F-6** Show that the derivative of an even function is odd, and the derivative of an odd function is even. (Write out the equation that says "$f$ is even", differentiate both sides, and use the chain rule.)

<details>
<summary>Solution</summary>

Following the hint, let $z = -x$. If $f$ is even, then $f(x) = f(z)$. Differentiate both sides, using the chain rule:

$$
f'(x) = f'(z)\frac{dz}{dx} = -f'(z), \qquad\text{since } \frac{dz}{dx} = -1.
$$

This says exactly that $f'$ is odd. Similarly, if $g$ is odd, then $g(x) = -g(z)$. Differentiate both sides, again using the chain rule:

$$
g'(x) = -g'(z)\frac{dz}{dx} = g'(z),
$$

so $g'$ is even.

</details>

**1F-7** Differentiate. All letters other than the independent and dependent variables occurring in the derivative denote constants.

b) $m = \dfrac{m_0}{\sqrt{1 - v^2/c^2}}$, $\dfrac{dm}{dv} = ?$   c) $F = \dfrac{mg}{(1 + r^2)^{3/2}}$, $\dfrac{dF}{dr} = ?$

<details>
<summary>Solution</summary>

b) $\dfrac{dm}{dv} = m_0 \cdot \left(-\dfrac12\right)\left(1 - \dfrac{v^2}{c^2}\right)^{-3/2} \cdot \left(\dfrac{-2v}{c^2}\right) = \dfrac{m_0v}{c^2(1 - v^2/c^2)^{3/2}}$

c) $\dfrac{dF}{dr} = mg \cdot \left(-\dfrac32\right)(1 + r^2)^{-5/2} \cdot 2r = \dfrac{-3mgr}{(1 + r^2)^{5/2}}$

</details>

## 1G. Higher Derivatives

**1G-1** Calculate $y''$ for the following functions: b) $\dfrac{x}{x + 5}$   c) $\dfrac{-5}{x + 5}$

<details>
<summary>Solution</summary>

b) $\dfrac{-10}{(x + 5)^3}$   c) $\dfrac{-10}{(x + 5)^3}$

(The two answers are the same by no coincidence: $\dfrac{x}{x + 5} = 1 - \dfrac{5}{x + 5}$, so the two functions differ by a constant.)

</details>

**1G-5 a)** Let $y = u(x)v(x)$. Find $y'$, $y''$ and $y'''$.

<details>
<summary>Solution</summary>

$$
y' = u'v + uv' \;\Longrightarrow\; y'' = u''v + 2u'v' + uv'' \;\Longrightarrow\; y''' = u'''v + 3u''v' + 3u'v'' + uv'''.
$$

(The coefficients are those of the binomial theorem: 1, 2, 1 and 1, 3, 3, 1. The original solution stops at $y''$; the $y'''$ formula is ours.)

</details>

## 1J. Trigonometric Functions

**1J-1** Differentiate the following functions:

a) $\sin(5x^2)$   e) $\dfrac{\sin x}{x^2}$   k) $\tan^2(3x)$

m) The following three functions have the same derivative: $\cos(2x)$, $\cos^2 x - \sin^2 x$, and $2\cos^2 x$. Verify this. Are the three functions equal? Justify your answer.

<details>
<summary>Solution</summary>

a) $10x\cos(5x^2)$

e) $\dfrac{x\cos x - 2\sin x}{x^3}$

k) $6\tan(3x)\sec^2(3x) = \dfrac{6\sin(3x)}{\cos^3(3x)}$

m) Apply the chain rule and the double-angle formulas repeatedly:

$$
\begin{aligned}
(\cos^2 x - \sin^2 x)' &= -2\cos x\sin x - 2\sin x\cos x = -4\cos x\sin x; \\
(2\cos^2 x)' &= -4\cos x\sin x; \\
(\cos(2x))' &= -2\sin(2x) = -2(2\sin x\cos x).
\end{aligned}
$$

The three functions have the same derivative, so they differ by constants. Indeed,

$$
\cos(2x) = \cos^2 x - \sin^2 x = 2\cos^2 x - 1 \qquad (\text{using } \sin^2 x = 1 - \cos^2 x).
$$

The first two are equal, and the third, $2\cos^2 x$, is larger than they are by 1.

(*Translator's note: the official solution to (e) reads $\dfrac{x\cos x - \sin x}{x^2}$, which is the derivative of $\dfrac{\sin x}{x}$; the problem asks about $\dfrac{\sin x}{x^2}$, whose quotient-rule derivative is $\dfrac{x^2\cos x - 2x\sin x}{x^4} = \dfrac{x\cos x - 2\sin x}{x^3}$. The official solution to (k) writes $x$ in the last step where $3x$ should be. Both have been corrected here.*)

</details>

**1J-2** Evaluate $\displaystyle\lim_{x \to \pi/2} \frac{\cos x}{x - \pi/2}$ by relating it to a value of $(\cos x)'$.

<details>
<summary>Solution</summary>

Since $\cos(\pi/2) = 0$,

$$
\lim_{x \to \pi/2} \frac{\cos x}{x - \pi/2} = \lim_{x \to \pi/2} \frac{\cos x - \cos(\pi/2)}{x - \pi/2} = \left.\frac{d}{dx}\cos x\right|_{x = \pi/2} = -\sin x\Big|_{x = \pi/2} = -1.
$$

</details>
