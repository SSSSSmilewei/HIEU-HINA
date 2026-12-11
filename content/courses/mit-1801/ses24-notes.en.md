# Examples of Linear Approximation

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Curves are Hard, Lines are Easy

How are linear approximations used? We'll start with an example, then discuss.

Suppose I want to know the value of $\ln(1.1)$. If I've memorized the formula $\ln(1 + x) \approx x$ for $x \approx 0$ I know right away that $\ln(1.1) \approx 0.1$ just by plugging in $x = 0.1$. (This works because 0.1 is “close enough” to zero.)

So what? The value of $\ln(1.1)$ is hard to compute; the value of 0.1 is easy. We used linear approximation to make a “hard” value “easy” to understand.

In general, $f(x)$ is hard to compute and $f(x_0) + f'(x_0)(x - x_0)$ is easy to compute (even though $f(x_0) + f'(x_0)(x - x_0)$ looks uglier). Look at the list below; evaluating the expressions on the left is hard and evaluating the ones on the right is easy:

$$
\begin{aligned}
\sin x &\approx x \\
\cos x &\approx 1 \\
e^x &\approx 1 + x \\
\ln(1 + x) &\approx x \\
(1 + x)^r &\approx 1 + rx
\end{aligned}
$$

That's the main advantage of linear approximation: it lets you work with expressions that are much easier to compute, which lets you make faster progress in solving problems.

## Clip 2: Linear Approximation of a Complicated Exponential

**Example 3** Find the linear approximation of $f(x) = \dfrac{e^{-3x}}{\sqrt{1 + x}}$ near $x = 0$. We could calculate $f'(x)$ and find $f'(0)$. But instead, we will do this by algebraically combining the linear approximations we already have.

From our list of linear approximations we have:

$$
e^x \approx 1 + x, \qquad (1 + x)^r \approx 1 + rx.
$$

So $\dfrac{1}{\sqrt{1 + x}} = (1 + x)^{-1/2} \approx 1 - \dfrac12x$.

We rewrite $\dfrac{e^{-3x}}{\sqrt{1 + x}}$ as $e^{-3x} \cdot (1 + x)^{-1/2}$, so that all we'll have to do is multiply two linear expressions to get our approximation:

$$
e^{-3x} \approx 1 + (-3x), \qquad \frac{1}{\sqrt{1 + x}} = (1 + x)^{-1/2} \approx 1 - \frac12x.
$$

Put these two approximations together to get:

$$
\frac{e^{-3x}}{\sqrt{1 + x}} \approx (1 - 3x)\left(1 - \frac12x\right) = 1 - \frac12x - 3x + \frac32x^2 = 1 - \frac72x + \frac32x^2.
$$

Remember that $x$ is a number close to 0, so $x^2$ is a number **very** close to 0. In fact, when working with linear approximations we assume that $x^2$ is so small that we can safely ignore it. Our approximation then becomes:

$$
\frac{e^{-3x}}{\sqrt{1 + x}} \approx 1 - \frac72x.
$$

When you're allowed to ignore all the higher degree terms—$x^2$, $x^3$ and so on—this sort of algebra becomes very simple. Why are we allowed to do that here and not in our algebra classes? For one thing, we're not calculating exact values, only approximations. We know that the graph of the tangent line probably isn't the same as the graph of the function; we've already decided that finding an exact value is too hard. For another thing, these approximations are only valid when $x$ is close to 0. If $x$ is $1/100$ then $x^2$ is $1/10000$. The $\frac32x^2$ we discarded has a value of $0.00015$ when $x = 0.01$. When $x$ is “small enough”, any terms involving $x^2$ are so small that they don't significantly affect the final estimate.

## Clip 3: Question: Can We Use the Original Formula?

Earlier, we found that:

$$
f(x) = \frac{e^{-3x}}{\sqrt{1 + x}} \approx 1 - \frac72x.
$$

Could we use a different method to get a linear approximation of the function $f(x)$?

Yes. We could calculate $f'$ and use the formula for linear approximation to find:

$$
f(x) \approx f(0) + f'(0)x.
$$

This must also be a linear approximation to $\dfrac{e^{-3x}}{\sqrt{1 + x}}$.

We can easily find that $f(0) = 1$. Computing $f'(x)$ by the product rule is an annoying, somewhat long computation. Because of what we've just done we know that $f'(0)$ must equal $-\dfrac72$. We used linear approximation as a shortcut to avoid computing $f'(0)$ directly.

When we study quadratic approximation we'll quickly see that combining approximations for complicated functions is far superior to differentiating them twice.

**Question**: If we find the linear approximation by differentiating, do we have to throw away an $x^2$ term?

**Answer**: No (no $x^2$ term would even arise that way). But remember that when $x$ is close to 0 throwing away an $x^2$ term has very little influence on our final value. Throwing away the $x^2$ was an easy way to simplify our expression; it's not something we should be trying to avoid here. (Linear approximation just captures the linear features of the function; we are not concerning ourselves with higher order terms here.)

## Clip 4: GPS Time Dilation Example

In this unit we're trying to learn about applications of the derivative to real problems. Here is one such example that involves math as well as physics.

**Example 4: Planet Quirk**

> Figure 1: Illustration of Example 4: a satellite moving with velocity $v$ speeding past “me” on planet Quirk.

Let's say I am on Planet Quirk, and that a satellite is whizzing overhead with a velocity $v$. The satellite has a clock on it that reports a time $T$. I have a watch that reports a time $T_m$. We want to calculate the **time dilation** (a concept from special relativity) that describes the difference between $T$ and $T_m$.

We borrow the following equation from special relativity:

$$
T_m = \frac{T}{\sqrt{1 - \dfrac{v^2}{c^2}}}.
$$

Again, $T_m$ is the time I measure on my wristwatch, and $T$ is the time measured on board the satellite. How different are $T_m$ and $T$?

To avoid dividing by a square root, we'll once again use linear approximation:

$$
\frac{T}{\sqrt{1 - \dfrac{v^2}{c^2}}} = \frac{T}{\sqrt{1 - u}} \approx T\left(1 + \frac12u\right),
$$

where $u = \dfrac{v^2}{c^2}$. (If you're wondering why we got $\left(1 + \frac12u\right)$ and not $\left(1 - \frac12u\right)$: in $(1 + x)^r \approx 1 + rx$, the expression $(1 - u)^{-1/2}$ corresponds to $x = -u$ and $r = -\frac12$.)

And so, we find that:

$$
T_m = \frac{T}{\sqrt{1 - \dfrac{v^2}{c^2}}} \approx T\left(1 + \frac12\frac{v^2}{c^2}\right).
$$

How does this affect you in the real world? GPS transmitters are mounted on satellites, the satellites are moving, and you might be moving too. According to special relativity, there will be a difference between the time on your GPS device and the time on the satellite. This time difference will affect the GPS device's estimate of your position.

The engineers who set up the GPS satellite system knew this and had to decide if they needed to take this into account when designing the system. It turns out that GPS satellites move at about $v = 4$ km/s and $c = 3 \times 10^5$ km/s, and so $\dfrac{v^2}{c^2} \approx 10^{-10}$ and $T_m \approx T(1.00000000005)$. There's hardly any difference between the times measured on the ground and in the satellite.

Because $\dfrac{v^2}{c^2}$ is very close to zero, our linear approximation should be quite close to the actual value of $T_m$. Another good reason for using linear approximation here is that if the answer is “the difference is too small to matter”, the person doing the calculation has no use for a more precise answer which may be more difficult to calculate.

Nevertheless, engineers used this very approximation (along with several other such approximations) to calibrate the radio transmitters on GPS satellites. The satellites transmit at a slightly offset frequency.

## Clip 5: Relative Error

We continue with our example of time dilation in GPS satellite operation. We started with the following formula from special relativity:

$$
T_m = \frac{T}{\sqrt{1 - \dfrac{v^2}{c^2}}}
$$

and used a linear approximation to find that:

$$
T_m \approx T\left(1 + \frac12\frac{v^2}{c^2}\right).
$$

This formula describes the difference due to time dilation between clocks on the ground and on the satellite. Algebraically, the difference is $\Delta T = T_m - T$; it turns out that there's a very simple relation between $T$, $\Delta T$, $v$ and $c$:

$$
T_m \approx T + T\left(\frac12\frac{v^2}{c^2}\right) \;\Longrightarrow\; \Delta T = T_m - T \approx T\left(\frac12\frac{v^2}{c^2}\right) \;\Longrightarrow\; \frac{\Delta T}{T} \approx \frac12\frac{v^2}{c^2}.
$$

In other words, the **relative error** (or percent error) $\dfrac{\Delta T}{T}$ caused by time dilation is proportional to the ratio $\dfrac{v^2}{c^2}$, which relates the speed of the satellite to the speed of light.

As in the example of falling stock prices, this value $\dfrac{\Delta T}{T}$ gives us an idea of the relative size of the error introduced by time dilation.
