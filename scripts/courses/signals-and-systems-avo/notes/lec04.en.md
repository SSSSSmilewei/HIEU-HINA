# Lecture 4: Convolution

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In Lecture 3 we introduced and defined a variety of system properties to which we will make frequent reference throughout the course. Of particular importance are the properties of linearity and time invariance, both because systems with these properties represent a very broad and useful class and because with just these two properties it is possible to develop some extremely powerful tools for system analysis and design.

A linear system has the property that the response to a linear combination of inputs is the same linear combination of the individual responses. The property of time invariance states that, in effect, the system is not sensitive to the time origin: if the input is shifted in time by some amount, then the output is simply shifted by the same amount.

The importance of linearity derives from the basic notion that for a linear system, if the system inputs can be decomposed as a linear combination of some basic inputs and the system response is known for each of the basic inputs, then the response can be constructed as the same linear combination of the responses to each of the basic inputs. Signals (or functions) can be decomposed as linear combinations of basic signals in a wide variety of ways — a Taylor series expansion, for example, expresses a function in polynomial form. However, in the context of signals and systems, it is particularly important to choose the basic signals so that in some sense the response is easy to compute. For systems that are both linear and time-invariant, there are two particularly useful choices: delayed impulses and complex exponentials. In this lecture we develop in detail the representation of both continuous-time and discrete-time signals as linear combinations of delayed impulses and its consequence for LTI systems; the decomposition into complex exponentials (Fourier analysis) is developed later in the series.

## Representing Signals with Shifted Impulses

A discrete-time signal can be written as a linear combination of shifted unit impulses: any sequence $x[n]$ satisfies

$$
x[n] = \sum_{k=-\infty}^{\infty} x[k]\,\delta[n-k]
$$

Read intuitively: the sequence takes the value $x[k]$ at $k$, which is the same as placing an impulse of weight $x[k]$ at position $k$. This is exactly the "signals decompose" idea from Lecture 3 made concrete. Treating the shifted impulse $\delta[n-k]$ as a gating sequence that equals 1 only at $n = k$, the sum above reconstructs $x[n]$ point by point.

## The Convolution Sum

Let $h[n]$ be the response of an LTI system to $\delta[n]$ (the unit impulse response). By time invariance, the response to the shifted impulse $\delta[n-k]$ is $h[n-k]$; by linearity, superposing these responses with the same weights gives the response to any input:

$$
y[n] = \sum_{k=-\infty}^{\infty} x[k]\,h[n-k]
$$

This is the **convolution sum**, written $y[n] = x[n] * h[n]$. The derivation is worth reading once more: linearity first takes the input apart, time invariance then shifts every impulse response into place, and linearity finally reassembles them. **An LTI system is completely characterized by its impulse response** — one of the most important conclusions of this course.

As a working recipe, compute the sum as "flip, shift, multiply, add": fix $n$, flip $h[k]$ into $h[-k]$, shift by $n$ to get $h[n-k]$, multiply pointwise against $x[k]$, and add up. The in-site Assignment 1 task "discrete linear convolution" programs exactly this definition.

## The Convolution Integral

For continuous time the procedure is much the same, except the signal is first represented as a linear combination of narrow rectangles (a staircase approximation to the time function): $x(t)$ is approximated by a sum of rectangles of width $\Delta$ and height $x(k\Delta)$. As $\Delta$ becomes infinitesimally small the rectangles behave like impulses, the superposition sum passes to an integral, and the signal representation becomes

$$
x(t) = \int_{-\infty}^{\infty} x(\tau)\,\delta(t-\tau)\,d\tau
$$

The same linearity-plus-time-invariance argument then yields the output representation:

$$
y(t) = \int_{-\infty}^{\infty} x(\tau)\,h(t-\tau)\,d\tau
$$

This is the **convolution integral**, closely parallel in its properties to the discrete-time convolution sum. The algebraic properties of convolution (commutativity, associativity, distributivity, and their consequences for cascaded and parallel LTI systems) are developed systematically in Lecture 5.

## Worked Examples

Consider $x[n] = u[n]$ (the unit step) and $h[n] = a^{n}u[n]$ (a causal exponential). Substituting into the convolution sum:

$$
y[n] = \sum_{k=0}^{n} a^{k} = \frac{1-a^{n+1}}{1-a}, \quad n \ge 0
$$

The upper limit is $n$ rather than infinity: $u[k]$ requires $k \ge 0$ while $h[n-k]$ requires $k \le n$. As $n \to \infty$ with $|a| < 1$, $y[n]$ converges to $\dfrac{1}{1-a}$ — the steady-state gain of the system under a step input is read off at a glance.

As a continuous-time example, convolve two rectangular pulses. If $x(t)$ and $h(t)$ are both unit rectangles on $[0, T]$, then $y(t)$ is a triangular pulse of duration $2T$: zero for $t < 0$ and $t > 2T$, with the integral over the overlapping region rising and then falling linearly. This **support-addition rule** (two signals supported on $[0, T]$ convolve to one supported on $[0, 2T]$) is a handy sanity check when computing convolutions.

## Summary

- Any signal can be decomposed as a linear combination of shifted impulses; this is the starting point of the convolution representation.
- An LTI system is completely characterized by its impulse response $h[n]$ (or $h(t)$); the output is the convolution of the input with the impulse response.
- The working recipe for both the sum and the integral is the same: flip, shift, multiply, add (integrate).
- Fixing the nonzero range first — using support endpoints — keeps the computation honest and short.

Lecture 5 continues with the algebraic properties of convolution and their consequences for system properties such as causality and stability.
