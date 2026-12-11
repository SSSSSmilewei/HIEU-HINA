# Problem Set 3: Approximation and Graphing

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part A of Unit 2 (Sessions 23–28). In the problems below, "Formula (2)" refers to the general linear approximation formula $f(x) \approx f(a) + f'(a)(x - a)$.

## 2A. Approximation

**2A-1** Find the linear approximation at 0 to $\sqrt{a + bx}$, once using Formula (2) and once using the basic approximation formulas. (Here $a$ and $b$ are constants; assume $a > 0$.)

<details>
<summary>Solution</summary>

$\dfrac{d}{dx}\sqrt{a + bx} = \dfrac{b}{2\sqrt{a + bx}}$, so by the formula, $f(x) \approx \sqrt a + \dfrac{b}{2\sqrt a}x$.

By algebra: $\sqrt{a + bx} = \sqrt a\sqrt{1 + \dfrac{bx}{a}} \approx \sqrt a\left(1 + \dfrac{bx}{2a}\right)$, the same as above.

</details>

**2A-3** Using the basic approximation formulas, find the linear approximation at 0 to $\dfrac{(1 + x)^{3/2}}{1 + 2x}$; then find it again using Formula (2).

<details>
<summary>Solution</summary>

$$
\frac{d}{dx}\left(\frac{(1 + x)^{3/2}}{1 + 2x}\right) = \frac{(1 + 2x) \cdot \frac32(1 + x)^{1/2} - (1 + x)^{3/2} \cdot 2}{(1 + 2x)^2} \;\Longrightarrow\; f'(0) = \frac32 - 2 = -\frac12,
$$

so $f(x) \approx 1 - \dfrac12x$.

Or by algebra: $\dfrac{(1 + x)^{3/2}}{1 + 2x} \approx \left(1 + \dfrac32x\right)(1 - 2x) \approx 1 - \dfrac12x$.

</details>

**2A-6** Find the quadratic approximation to $\tan\theta$ when $\theta \approx 0$.

<details>
<summary>Solution</summary>

$$
\tan\theta = \frac{\sin\theta}{\cos\theta} \approx \frac{\theta}{1 - \theta^2/2} \approx \theta(1 + \theta^2/2) \approx \theta.
$$

(The term $\theta \cdot \theta^2/2$ is of degree three, so it is dropped from a quadratic approximation; thus the quadratic approximation to $\tan\theta$ is just $\theta$, with no quadratic term.)

</details>

**2A-11** For an ideal gas at constant temperature, the pressure $p$ and the volume $v$ obey the equation $pv^k = C$, where $k$ and $C$ are constants. If the volume is changed slightly from $v_0$ to $v_0 + \Delta v$, what quadratic approximation would you use to express the pressure $p$ in terms of $\Delta v$? (Find the approximation valid when $\Delta v \approx 0$.)

<details>
<summary>Solution</summary>

$$
pv^k = C \;\Longrightarrow\; p = Cv^{-k} = C(v_0 + \Delta v)^{-k} = Cv_0^{-k}\left(1 + \frac{\Delta v}{v_0}\right)^{-k} \approx \frac{C}{v_0^k}\left(1 - k\frac{\Delta v}{v_0} + \frac{k(k + 1)}{2}\left(\frac{\Delta v}{v_0}\right)^2\right).
$$

</details>

**2A-12** Give the indicated type of approximation at the indicated point. (This problem should be done after logarithms and exponential functions have been studied.)

a) $\dfrac{e^x}{1 - x}$ (quadratic, $x \approx 0$)   d) $\ln\cos x$ (quadratic, $x \approx 0$)   e) $x\ln x$ (quadratic, $x \approx 1$) (Hint: let $x = 1 + h$.)

<details>
<summary>Solution</summary>

a) $\dfrac{e^x}{1 - x} \approx \left(1 + x + \dfrac{x^2}{2}\right)(1 + x + x^2) \approx 1 + 2x + \dfrac52x^2$.

d) $\ln(\cos x) \approx \ln\left(1 - \dfrac{x^2}{2}\right) \approx -\dfrac{x^2}{2}$ (since $\ln(1 + h) \approx h$).

e) $x\ln x = (1 + h)\ln(1 + h) \approx (1 + h)\left(h - \dfrac{h^2}{2}\right) \approx h + \dfrac{h^2}{2}$, so $x\ln x \approx (x - 1) + \dfrac{(x - 1)^2}{2}$.

</details>

## 2B. Graphing

**2B-2** Find the inflection points of the graphs of the following functions: a) $y = x^3 - 3x + 1$   e) $y = \dfrac{x}{x + 4}$   h) $y = e^{-x^2}$

<details>
<summary>Solution</summary>

a) There is just one inflection point, $x = 0$. ($y'' = 6x$)

e) There are no inflection points. $y = 1 - \dfrac{4}{x + 4}$, and $y'' = \dfrac{-8}{(x + 4)^3}$. The sign of $y''$ changes at $x = -4$, but that point is a singularity of the function (the function is not defined there), not an inflection point.

h) $y'' = (-2 + 4x^2)e^{-x^2}$. So there are two inflection points, $x = \pm\dfrac{1}{\sqrt2}$.

(*Translator's note: the official solution to e) gives the second derivative $-8/(x + 1)^3$ of a different function, which does not match the stated problem; it is recomputed here for $y = x/(x + 4)$, and the conclusion — no inflection points — is unchanged.*)

</details>

**2B-4** Let $f$ be a continuous function on $0 \le x \le 10$. Sketch the graph from the following description: $f$ is zero at 4, 7 and 9; $f'(x)$ is positive on $0 < x < 5$ and $8 < x < 10$, and negative on $5 < x < 8$. From this information, what can you say for sure about the maximum and minimum values of $f$? About where they are attained?

<details>
<summary>Solution</summary>

(The official solution only gives a rough sketch and the conclusion "the maximum is attained at $x = 5$ or $x = 10$, and the minimum at $x = 0$ or $x = 8$"; the verbal explanation below is ours.)

$f$ is increasing on $[0, 5]$ and passes through zero at 4, so $f(0) < 0$ and $f(5) > 0$; it is decreasing on $[5, 8]$ and passes through zero at 7, so $f(8) < 0$; it is increasing on $[8, 10]$ and passes through zero at 9, so $f(10) > 0$. Roughly, the graph rises from negative values, crosses the $x$-axis at 4, reaches a local high point at 5, descends through the $x$-axis at 7, reaches a local low point at 8, then rises through the $x$-axis at 9.

What can be said for certain: the maximum is positive and can only be attained at $x = 5$ or $x = 10$; the minimum is negative and can only be attained at $x = 0$ or $x = 8$. But the given information does not determine which of $f(5)$ and $f(10)$ is larger, or which of $f(0)$ and $f(8)$ is smaller.

</details>

**2B-6** a) Find a cubic polynomial that has a local maximum at $x = -1$ and a local minimum at $x = 1$.

b) Sketch the graph of your cubic on $-3 \le x \le 3$.

<details>
<summary>Solution</summary>

a) Try $y' = (x + 1)(x - 1) = x^2 - 1$. Then $y = x^3/3 - x + c$. The constant $c$ does not matter, so take $c = 0$. Multiplying by 3 is more convenient:

$$
y = x^3 - 3x.
$$

b) This is an odd function, with local minimum $y(1) = -2$ and local maximum $y(-1) = 2$. The endpoint values are $y(3) = 18$ and $y(-3) = -18$. The graph is steep near the endpoints: $y'(3) = 24$.

(*Translator's note: the original prints $y'(3) = 8$; by $y' = 3x^2 - 3$, the value should be 24, and this has been corrected here.*)

</details>

**2B-7** a) Show that if $f(x)$ is increasing and differentiable at $a$, then $f'(a) \ge 0$. (You may use the fact that the limit of a positive function is $\ge 0$.)

b) The conclusion of part (a) cannot be strengthened to $f'(a) > 0$. Explain why the proof of (a) does not show that $f'(a) > 0$, and give a counterexample to the conclusion $f'(a) > 0$ (that is, an example for which it fails).

<details>
<summary>Solution</summary>

a) $f'(a) = \displaystyle\lim_{\Delta x \to 0} \frac{\Delta y}{\Delta x}$. If $y$ is increasing, then $\Delta x > 0 \Rightarrow \Delta y > 0$ and $\Delta x < 0 \Rightarrow \Delta y < 0$. So $\dfrac{\Delta y}{\Delta x} > 0$ in both cases. Therefore $\displaystyle\lim_{\Delta x \to 0} \frac{\Delta y}{\Delta x} \ge 0$.

b) The proof fails in the last step: $\dfrac{\Delta y}{\Delta x} > 0$ does not imply $\displaystyle\lim_{\Delta x \to 0} \frac{\Delta y}{\Delta x} > 0$.

(A limit does not preserve strict inequalities, only non-strict ones. For example, $u^2 > 0$ when $u \ne 0$, but $\displaystyle\lim_{u \to 0} u^2 = 0$, which is $\ge 0$, not $> 0$.)

Counterexample: $f(x) = x^3$ is increasing for all $x$, but $f'(0) = 0$.

</details>
