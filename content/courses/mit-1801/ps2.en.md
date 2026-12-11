# Problem Set 2: Differentiation (Part II)

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part B of Unit 1 (Sessions 13–20): implicit differentiation, inverse functions, exponentials and logarithms, and hyperbolic functions.

## 1F. Chain Rule, Implicit Differentiation

**1F-3** Use implicit differentiation to find $y = x^{1/n}$ for $dy/dx$.

<details>
<summary>Solution</summary>

$y = x^{1/n} \Rightarrow y^n = x \Rightarrow ny^{n-1}y' = 1$. So

$$
y' = \frac{1}{ny^{n-1}} = \frac1n y^{1-n} = \frac1n x^{\frac1n - 1}.
$$

</details>

**1F-5** Find all the points on the curve $\sin x + \sin y = 1/2$ at which the tangent line is horizontal. (This is a family of curves with a periodic, repeating pattern, since the equation is unchanged under the changes $y \to y + 2\pi$ and $x \to x + 2\pi$.)

<details>
<summary>Solution</summary>

Implicit differentiation gives $\cos x + y'\cos y = 0$. A horizontal tangent means $y' = 0$, so $\cos x = 0$. These are the points $x = \pi/2 + k\pi$, for every integer $k$.

Recall that $\sin(\pi/2 + k\pi) = (-1)^k$, which is 1 when $k$ is even and $-1$ when $k$ is odd. So at $x = \pi/2 + k\pi$, we get $\pm1 + \sin y = 1/2$, that is, $\sin y = \mp1 + 1/2$. But $\sin y = 3/2$ has no solution, so solutions exist only for even $k$; then $\sin y = -1 + 1/2 = -1/2$, so $y = -\pi/6 + 2n\pi$ or $y = 7\pi/6 + 2n\pi$.

Altogether there are two grids of points, at the vertices of squares of side $2\pi$:

$$
(\pi/2 + 2k\pi,\; -\pi/6 + 2n\pi) \qquad\text{and}\qquad (\pi/2 + 2k\pi,\; 7\pi/6 + 2n\pi), \qquad k, n \text{ are arbitrary integers}.
$$

</details>

**1F-8** Calculate the following derivatives by implicit differentiation. All letters other than the independent and dependent variables occurring in the derivative denote constants.

a) $V = \dfrac13\pi r^2h$, $\dfrac{dr}{dh} = ?$ = ?   c) $c^2 = a^2 + b^2 - 2ab\cos\theta$, $\dfrac{da}{db} = ?$ = ?

<details>
<summary>Solution</summary>

a) $V = \dfrac13\pi r^2h \Rightarrow 0 = \dfrac13\pi(2rr'h + r^2) \Rightarrow r' = \dfrac{-r^2}{2rh} = \dfrac{-r}{2h}$.

c) Differentiate $c^2 = a^2 + b^2 - 2ab\cos\theta$ with respect to $b$, holding $c$ and $\theta$ constant:

$$
0 = 2aa' + 2b - 2\cos\theta(a'b + a) \;\Longrightarrow\; a' = \frac{-2b + 2a\cos\theta}{2a - 2b\cos\theta} = \frac{a\cos\theta - b}{a - b\cos\theta}.
$$

</details>

## 1G. Higher Derivatives

**1G-4** Find a formula for the $n$-th derivative $y^{(n)}$ of $y = 1/(x + 1)$.

<details>
<summary>Solution</summary>

$y = (x + 1)^{-1}$, so $y^{(1)} = -(x + 1)^{-2}$, $y^{(2)} = (-1)(-2)(x + 1)^{-3}$, $y^{(3)} = (-1)(-2)(-3)(x + 1)^{-4}$. The pattern is

$$
y^{(n)} = (-1)^n\,n!\,(x + 1)^{-n-1}.
$$

</details>

**1G-5 b)** Let $y = u(x)v(x)$. The general formula for the $n$-th derivative $y^{(n)}$ is called the **Leibniz formula**; it uses the same coefficients as the binomial theorem:

$$
y^{(n)} = u^{(n)}v + \binom n1 u^{(n-1)}v^{(1)} + \binom n2 u^{(n-2)}v^{(2)} + \cdots + uv^{(n)}.
$$

Use it to check the answer to 1G-5 a) (see Problem Set 1), and to calculate $y^{(p+q)}$ for $y = x^p(1 + x)^q$.

<details>
<summary>Solution</summary>

For $n = 1$ and $n = 2$, the formula above agrees with the results of part a).

To compute $y^{(p+q)}$ for $y = x^p(1 + x)^q$, let $u = x^p$ and $v = (1 + x)^q$, with $n = p + q$. The only nonzero term in the Leibniz formula is $\dbinom np u^{(p)}v^{(q)}$, since in every other term either $u$ is differentiated more than $p$ times, or $v$ more than $q$ times, making it 0. For $u = x^p$, $u^{(p)} = p!$ and $v^{(q)} = q!$, so

$$
y^{(p+q)} = \binom np p!\,q! = \frac{n!}{p!\,q!} \cdot p!\,q! = n! = (p + q)!.
$$

</details>

## 1H. Exponentials and Logarithms: Algebra

**1H-1** A radioactive substance decays according to $y = y_0e^{-kt}$. Its **half-life** $\lambda$ is defined to be the time it takes for the amount present to decrease to $1/2$ of the initial amount $y_0$.

a) Express the half-life $k$ in terms of $\lambda$. (Derive it from scratch — do not just plug into a formula given here or somewhere else.)

b) Use your expression for $\lambda$ to show that if the amount at time $t_1$ is $y_1$, then the amount at time $t_1 + \lambda$ is $y_1/2$, no matter what $t_1$ is.

<details>
<summary>Solution</summary>

a) To find when $y = y_0/2$, we must solve $\dfrac{y_0}{2} = y_0e^{-kt}$, that is, $\dfrac12 = e^{-kt}$. Take $\ln$ of both sides: $-\ln 2 = -kt$, so

$$
\lambda = \frac{\ln 2}{k}.
$$

b) By assumption, $y_1 = y_0e^{-kt_1}$. Then

$$
y_0e^{-k(t_1 + \lambda)} = y_0e^{-kt_1} \cdot e^{-k\lambda} = y_1 \cdot e^{-\ln 2} = \frac{y_1}{2}.
$$

(*Translator's note: the original solution writes the exponent as $e^{kt_1}$ and gives $\lambda = -\ln 2/k$, with signs inconsistent with the assumed law $e^{-kt}$; here everything is written consistently in terms of $e^{-kt}$.*)

</details>

**1H-2** A solution containing a high concentration of hydrogen ions (i.e., a strong acid) is diluted with an equal volume of water. By roughly how much does its pH change? (Express $(\text{pH})_{\text{diluted}}$ in terms of $(\text{pH})_{\text{initial}}$.)

<details>
<summary>Solution</summary>

$\text{pH} = -\log_{10}[\mathrm{H}^+]$; by assumption, $[\mathrm{H}^+]_{\text{diluted}} = \frac12[\mathrm{H}^+]_{\text{initial}}$. Take $-\log_{10}$ of both sides (note that $\log 2 \approx 0.3$):

$$
-\log[\mathrm{H}^+]_{\text{diluted}} = \log 2 - \log[\mathrm{H}^+]_{\text{initial}} \;\Longrightarrow\; \text{pH}_{\text{diluted}} = \text{pH}_{\text{initial}} + \log 2 \approx \text{pH}_{\text{initial}} + 0.3.
$$

</details>

**1H-3 a)** Solve for $y$: $\ln(y + 1) + \ln(y - 1) = 2x + \ln x$.

**1H-5 b)** Solve for $x$ (hint: let $u = e^x$ and solve for $u$ first): $y = e^x + e^{-x}$.

<details>
<summary>Solution</summary>

These two problems are the same as problems 1 and 5 in the Session 17 worked examples; see there for the details.

1H-3 a) Exponentiate both sides and solve for $y$: $(y + 1)(y - 1) = e^{2x} \cdot x \Rightarrow y^2 - 1 = xe^{2x} \Rightarrow y = \sqrt{xe^{2x} + 1}$ (since $y > 0$).

1H-5 b) Let $u = e^x$; then $u + \dfrac1u = y$, i.e., $u^2 - yu + 1 = 0$, so $u = \dfrac{y \pm \sqrt{y^2 - 4}}{2} = e^x$; taking logs:

$$
x = \ln\left(\frac{y \pm \sqrt{y^2 - 4}}{2}\right).
$$

</details>

## 1I. Exponentials and Logarithms: Calculus

**1I-1** Differentiate the following functions:

c) $e^{-x^2}$   d) $x\ln x - x$   e) $\ln(x^2)$   f) $(\ln x)^2$   m) $(1 - e^x)/(1 + e^x)$

<details>
<summary>Solution</summary>

c) $-2xe^{-x^2}$   d) $\ln x$   e) $2/x$   f) $2(\ln x)/x$   m) $-2e^x/(1 + e^x)^2$

</details>

**1I-4 a)** Using $\displaystyle\lim_{n \to \infty}\left(1 + \frac1n\right)^n = e$, evaluate $\displaystyle\lim_{n \to \infty}\left(1 + \frac1n\right)^{3n}$.

<details>
<summary>Solution</summary>

$$
\left(1 + \frac1n\right)^{3n} = \left(\left(1 + \frac1n\right)^n\right)^3 \longrightarrow e^3 \qquad (n \to \infty).
$$

</details>

## 5A. Inverse Trig Functions and Hyperbolic Functions

**5A-1** Evaluate:

a) $\tan^{-1}\sqrt3$   b) $\sin^{-1}(\sqrt3/2)$

c) If $\theta = \tan^{-1}5$, find $\sin\theta$, $\cos\theta$ and $\sec\theta$.

<details>
<summary>Solution</summary>

a) $\tan^{-1}\sqrt3 = \dfrac{\pi}{3}$   b) $\sin^{-1}\left(\dfrac{\sqrt3}{2}\right) = \dfrac{\pi}{3}$

c) $\tan\theta = 5$. Draw a right triangle with opposite side 5, adjacent side 1, and hypotenuse $\sqrt{26}$; then $\sin\theta = 5/\sqrt{26}$, $\cos\theta = 1/\sqrt{26}$, and $\sec\theta = \sqrt{26}$.

</details>

**5A-3** Calculate the derivatives with respect to $x$ of the following functions:

f) $\sin^{-1}(a/x)$   g) $\tan^{-1}\left(x/\sqrt{1 - x^2}\right)$   h) $\sin^{-1}\sqrt{1 - x}$

<details>
<summary>Solution</summary>

f) Chain rule:

$$
\frac{d}{dx}\sin^{-1}(a/x) = \frac{1}{\sqrt{1 - (a/x)^2}} \cdot \frac{-a}{x^2} = \frac{-a}{x\sqrt{x^2 - a^2}}.
$$

(assuming $x > 0$ here.)

g) Let $y = x/\sqrt{1 - x^2}$; then $dy/dx = (1 - x^2)^{-3/2}$ and $1 + y^2 = 1/(1 - x^2)$. So

$$
\frac{d}{dx}\tan^{-1}y = \frac{dy/dx}{1 + y^2} = (1 - x^2)^{-3/2}(1 - x^2) = \frac{1}{\sqrt{1 - x^2}}.
$$

Why is this the same as the derivative of $\sin^{-1}x$? (Think: if $\theta = \sin^{-1}x$, then $\tan\theta = x/\sqrt{1 - x^2}$.)

h) Let $y = \sqrt{1 - x}$; then $dy/dx = -1/(2\sqrt{1 - x})$ and $1 - y^2 = x$. So

$$
\frac{d}{dx}\sin^{-1}y = \frac{dy/dx}{\sqrt{1 - y^2}} = \frac{-1}{2\sqrt{x(1 - x)}}.
$$

</details>

**5A-5** a) Find the critical points, inflection points, and symmetry of $y = \sinh x$, and its limits as $x \to \infty$ and $x \to -\infty$; then sketch its graph.

b) Give a suitable definition for $\sinh^{-1}x$ (the inverse hyperbolic sine), sketch its graph, and indicate its domain.

c) Calculate $\dfrac{d}{dx}\sinh^{-1}x$.

<details>
<summary>Solution</summary>

a)

$$
y = \sinh x = \frac{e^x - e^{-x}}{2}, \qquad y' = \cosh x = \frac{e^x + e^{-x}}{2}, \qquad y'' = \sinh x.
$$

$y'$ is never zero, so there are no critical points. The inflection point is at $x = 0$, where the slope is 1. The function $y$ is odd; for large $x$ it looks like $e^x/2$ (tending to $\infty$ as $x \to \infty$, and to $-\infty$ as $x \to -\infty$).

("Critical point" and "inflection point" are Unit 2 notions: a critical point is a point where $y' = 0$ holds, an inflection point is where the concavity changes.)

b) $y = \sinh^{-1}x \iff x = \sinh y$. The domain is the whole $x$-axis. The graph is the reflection of the graph of $\sinh x$ about the line $y = x$.

c) Differentiate $x = \sinh y$ implicitly with respect to $x$:

$$
1 = \cosh y \cdot \frac{dy}{dx} \;\Longrightarrow\; \frac{dy}{dx} = \frac{1}{\cosh y} = \frac{1}{\sqrt{\sinh^2 y + 1}} \;\Longrightarrow\; \frac{d}{dx}\sinh^{-1}x = \frac{1}{\sqrt{x^2 + 1}}.
$$

</details>
