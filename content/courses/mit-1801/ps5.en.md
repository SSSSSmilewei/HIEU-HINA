# Problem Set 5: The Mean Value Theorem, Antiderivatives and Differential Equations

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part C of Unit 2 (Sessions 34–40). In the problems below, "Form (1)" refers to $\dfrac{f(b) - f(a)}{b - a} = f'(c)$ and "Form (2)" refers to $f(b) = f(a) + f'(c)(b - a)$.

## 2G. The Mean Value Theorem

**2G-1 b)** For the function $\ln x$ on the interval $[1, 2]$, find explicitly the point $c$ whose existence is guaranteed by the Mean Value Theorem. (Use Form (1).)

<details>
<summary>Solution</summary>

The secant slope $= \ln 2$; $f'(x) = \dfrac1x \Rightarrow f'(c) = \ln 2$ when $c = \dfrac{1}{\ln 2}$ (about 1.44, which is indeed between 1 and 2).

</details>

**2G-2 b)** Use Form (2) to show that $\sqrt{1 + x} < 1 + \dfrac x2$ when $x > 0$.

<details>
<summary>Solution</summary>

$\dfrac{d}{dx}\sqrt{1 + x} = \dfrac{1}{2\sqrt{1 + x}}$, so applying Form (2) on $[0, x]$:

$$
\sqrt{1 + x} = 1 + \frac{1}{2\sqrt{1 + c}}x < 1 + \frac12x,
$$

since $c > 0$ (so $\sqrt{1 + c} > 1$).

</details>

**2G-5** a) Suppose $f''(x)$ exists on the interval $I$, and that $f(x)$ vanishes at the three distinct points $a < b < c$ of $I$. Show that there is a point $p$ in $[a, c]$ at which $f''(p) = 0$.

b) Illustrate part (a) for the cubic $f(x) = (x - a)(x - b)(x - c)$.

<details>
<summary>Solution</summary>

a) Suppose $f(x)$ vanishes at the points $a$, $b$ and $c$.

By Rolle's theorem (the special case of the Mean Value Theorem in which $f(a) = f(b)$), there are points $q_1 \in (a, b)$ and $q_2 \in (b, c)$ with $f'(q_1) = 0$ and $f'(q_2) = 0$.

Applying Rolle's theorem again to $f'(x)$, between $q_1$ and $q_2$, gives a point $p$ with $f''(p) = 0$. Since $p$ lies between $q_1$ and $q_2$, it also lies between $a$ and $c$.

b) (*Ours; the official solution does not cover this part.*) Expanding $f(x) = x^3 - (a + b + c)x^2 + \cdots$, we get $f''(x) = 6x - 2(a + b + c)$, which vanishes at $p = \dfrac{a + b + c}{3}$. The average of three numbers certainly lies between the smallest, $a$, and the largest, $c$, as predicted by part (a). The point $p$ is the inflection point of the cubic's graph.

</details>

**2G-6** Use Form (2) of the Mean Value Theorem to show that, on the interval $[a, b]$:

a) $f'(x) > 0 \Rightarrow f(x)$ is increasing;   b) $f'(x) = 0 \Rightarrow f(x)$ is constant.

<details>
<summary>Solution</summary>

a) Given two points $x_1$ and $x_2$ with $a \le x_1 < x_2 \le b$, we have

$$
f(x_2) = f(x_1) + f'(c)(x_2 - x_1), \qquad x_1 < c < x_2.
$$

Since $f'(x) > 0$ on $[a, b]$, we have $f'(c) > 0$; and $x_2 - x_1 > 0$. So $f(x_2) > f(x_1)$, which shows that $f(x)$ is increasing.

b) We have $f(x) = f(a) + f'(c)(x - a)$, where $a < c < x$. Since $f'(c) = 0$, we have $f(x) = f(a)$ for all $a \le x \le b$, which shows that $f(x)$ is constant on $[a, b]$.

</details>

## 3A. Differentials and Indefinite Integrals

**3A-1** Calculate the differentials $df(x)$ of the following functions: d) $d(e^{3x}\sin x)$

e) If $\sqrt x + \sqrt y = 1$, express $x$ in terms of $dx$ and $dy$.

<details>
<summary>Solution</summary>

d) $(3e^{3x}\sin x + e^{3x}\cos x)\,dx$

e) $\dfrac{1}{2\sqrt x}dx + \dfrac{1}{2\sqrt y}dy = 0$, so

$$
dy = -\frac{\frac{1}{2\sqrt x}dx}{\frac{1}{2\sqrt y}} = -\frac{\sqrt y}{\sqrt x}dx = -\frac{1 - \sqrt x}{\sqrt x}dx = \left(1 - \frac{1}{\sqrt x}\right)dx.
$$

</details>

**3A-2** Calculate the following indefinite integrals:

a) $\displaystyle\int (2x^4 + 3x^2 + x + 8)\,dx$   c) $\displaystyle\int \sqrt{8 + 9x}\,dx$   e) $\displaystyle\int \frac{x}{\sqrt{8 - 2x^2}}\,dx$

g) $\displaystyle\int 7x^4e^{x^5}\,dx$   i) $\displaystyle\int \frac{dx}{3x + 2}$   k) $\displaystyle\int \frac{x}{x + 5}\,dx$ (write $\dfrac{x}{x + 5} = 1 + \ldots$)

<details>
<summary>Solution</summary>

a) $\dfrac25x^5 + x^3 + \dfrac{x^2}{2} + 8x + c$

c) **Method 1** (the slow way): substitute $u = 8 + 9x$, $du = 9\,dx$. Then

$$
\int \sqrt{8 + 9x}\,dx = \int u^{1/2}\frac19\,du = \frac19 \cdot \frac23u^{3/2} + c = \frac{2}{27}(8 + 9x)^{3/2} + c.
$$

**Method 2** (guess and check): guessing the form of the antiderivative and then fixing the leading constant factor is often faster. Guess $(8 + 9x)^{3/2}$:

$$
\frac{d}{dx}(8 + 9x)^{3/2} = \frac32 \cdot 9(8 + 9x)^{1/2} = \frac{27}{2}(8 + 9x)^{1/2}.
$$

So multiply the guess by $\frac{2}{27}$ to make the derivative come out right; the answer is $\dfrac{2}{27}(8 + 9x)^{3/2} + c$.

e) $\displaystyle\int \frac{x}{\sqrt{8 - 2x^2}}\,dx = -\frac{\sqrt{8 - 2x^2}}{2} + c$

The remaining parts should be done in your head by Method 2: write down the right form of the answer, then fix the leading coefficient.

g) $\dfrac75e^{x^5} + c$

i) $\dfrac13\ln(3x + 2) + c$. For comparison, see how slow the substitution is: $u = 3x + 2$, $du = 3\,dx$, so $\displaystyle\int \frac{dx}{3x + 2} = \int \frac{\frac13du}{u} = \frac13\ln u + c = \frac13\ln(3x + 2) + c$.

k)

$$
\int \frac{x}{x + 5}\,dx = \int \left(1 - \frac{5}{x + 5}\right)dx = x - 5\ln(x + 5) + c.
$$

In Unit 5, this algebraic trick will be treated in detail as part of a general method; behind it is long division of polynomials.

(Strictly speaking, the $\ln$ in these answers should be written as $\ln|\cdot|$; we follow the original's notation here, assuming the arguments are positive.)

</details>

**3A-3** Calculate the following indefinite integrals:

a) $\displaystyle\int \sin(5x)\,dx$   c) $\displaystyle\int \cos^2 x\sin x\,dx$   e) $\displaystyle\int \sec^2(x/5)\,dx$   g) $\displaystyle\int \sec^9 x\tan x\,dx$

<details>
<summary>Solution</summary>

a) $-\dfrac15\cos(5x) + c$

c) $-\dfrac13\cos^3 x + c$

e) $5\tan(x/5) + c$

g) $u = \sec x$, $du = \sec x\tan x\,dx$,

$$
\int \sec^9 x\tan x\,dx = \int (\sec x)^8\sec x\tan x\,dx = \frac19\sec^9 x + c.
$$

</details>

## 3F. Differential Equations: Separation of Variables

**3F-1** Solve the following differential equations: c) $\dfrac{dy}{dx} = \dfrac{3}{\sqrt y}$   d) $\dfrac{dy}{dx} = xy^2$

<details>
<summary>Solution</summary>

c) $y^{1/2}\,dy = 3\,dx \Rightarrow \dfrac23y^{3/2} = 3x + c \Rightarrow y = \left(\dfrac{9x}{2} + a\right)^{2/3}$, where $a = \frac32c$.

d) $y^{-2}\,dy = x\,dx \Rightarrow -y^{-1} = \dfrac{x^2}{2} + c \Rightarrow y = \dfrac{-1}{x^2/2 + c}$.

</details>

**3F-2** Solve the following differential equations with the given initial conditions, and evaluate the solution at the given value of $x$:

a) $\dfrac{dy}{dx} = 4xy$, $y(1) = 3$. Find $y(3)$.

e) $\dfrac{dy}{dx} = e^y$, $y(3) = 0$. Find $y(0)$. For which $x$ is the solution $y$ defined?

<details>
<summary>Solution</summary>

a) Answer: $3e^{16}$.

$$
y^{-1}\,dy = 4x\,dx \;\Longrightarrow\; \ln y = 2x^2 + c.
$$

$y(1) = 3 \Rightarrow \ln 3 = 2 + c \Rightarrow c = \ln 3 - 2$. So $\ln y = 2x^2 + (\ln 3 - 2)$. At $x = 3$, $y = e^{18 + \ln 3 - 2} = 3e^{16}$.

e) Answer: at $x = 0$, $y = -\ln 4$. The solution is defined on $-\infty < x < 4$.

$$
e^{-y}\,dy = dx \;\Longrightarrow\; -e^{-y} = x + c.
$$

$y(3) = 0 \Rightarrow -e^0 = 3 + c \Rightarrow c = -4$. So $y = -\ln(4 - x)$, and $y(0) = -\ln 4$. The solution is defined only for $x < 4$.

</details>

**3F-4** Newton's law of cooling says that the rate of change of temperature is proportional to the temperature difference. In symbols: if the temperature of an object at time $t$ is $T$, and the surroundings are at a constant temperature $T_e$ (the $e$ stands for "external"), then the rate of change of $T$ is

$$
\frac{dT}{dt} = k(T_e - T).
$$

The constant $k > 0$ is the proportionality constant; it depends on properties of the object such as its specific heat and its surface area.

b) If the initial temperature at $t = 0$ is $T_0$, find a formula for $T$.

c) Show that $T \to T_e$ as $t \to \infty$.

d) A metal ingot leaves the furnace at a temperature of 680 °C and is placed in a room at 40 °C. It cools to 200 °C in 8 hours. How many hours does it take to cool from 680 °C down to 50 °C? (It is simplest to track the temperature difference $T - T_e$ rather than $T$: the difference decays exponentially.)

<details>
<summary>Solution</summary>

b) Separate variables and integrate:

$$
(T - T_e)^{-1}\,dT = -k\,dt \;\Longrightarrow\; \ln|T - T_e| = -kt + c.
$$

Taking exponentials, $T - T_e = \pm e^ce^{-kt} = Ae^{-kt}$. The initial condition $T(0) = T_0$ means $A = T_0 - T_e$. Thus

$$
T = T_e + (T_0 - T_e)e^{-kt}.
$$

c) Since $k > 0$, $e^{-kt} \to 0$ as $t \to \infty$. So

$$
T = T_e + (T_0 - T_e)e^{-kt} \longrightarrow T_e \qquad (t \to \infty).
$$

d) $T - T_e = (T_0 - T_e)e^{-kt}$. The data are $T_0 = 680$, $T_e = 40$, $T(8) = 200$. So

$$
200 - 40 = (680 - 40)e^{-8k} \;\Longrightarrow\; e^{-8k} = \frac{160}{640} = \frac14 \;\Longrightarrow\; -8k = -\ln 4.
$$

The number of hours $t$ needed to cool to 50 °C satisfies

$$
50 - 40 = 640e^{-kt} \;\Longrightarrow\; e^{-kt} = \frac{1}{64} \;\Longrightarrow\; -kt = -3\ln 4.
$$

To solve the two equations on the right simultaneously for $t$, the simplest way is to divide the lower one by the upper one, giving $\dfrac t8 = 3$, so $t = 24$ hours.

</details>

**3F-8 b)** Find all the plane curves in the first quadrant such that, for every point $P$ on the curve, $P$ bisects the segment cut from the tangent line at $P$ by the first quadrant.

<details>
<summary>Solution</summary>

Let $P = (x, y)$; let the tangent meet the $x$-axis at $Q$, and let $P_0$ be the projection of $P$ onto the $x$-axis. If $P$ bisects the tangent segment, then $P_0$ bisects $OQ$ (by Euclidean geometry). So $P_0Q = x$ (since $OP_0 = x$).

The slope of the tangent is then $y' = \dfrac{-y}{x}$, that is, $\dfrac{dy}{y} = -\dfrac{dx}{x}$, so $\ln y = -\ln x + c_1$.

Taking exponentials: $y = \dfrac1x \cdot e^{c_1} = \dfrac cx$, with $c > 0$. These curves are hyperbolas.

</details>
