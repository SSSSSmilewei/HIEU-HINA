# Lecture 3: Signals and Systems: Part II

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In addition to the sinusoidal and exponential signals discussed in the previous lecture, other important basic signals are the unit step and the unit impulse. In this lecture we discuss these signals and then proceed to a discussion of systems, first in general and then in terms of various classes of systems defined by specific system properties.

The unit step, both for continuous and discrete time, is zero for negative time and unity for positive time. In discrete time the unit step is a well-defined sequence, whereas in continuous time there is the mathematical complication of a discontinuity at the origin. A similar distinction applies to the unit impulse. In discrete time the unit impulse is simply a sequence that is zero except at $n = 0$, where it is unity. In continuous time it is somewhat badly behaved mathematically: of infinite height and zero width but with a finite area.

The unit step and unit impulse are closely related. In discrete time the unit impulse is the first difference of the unit step, and the unit step is the running sum of the unit impulse. Correspondingly, in continuous time the unit impulse is the derivative of the unit step, and the unit step is the running integral of the impulse. As stressed in the lecture, the fact that it is a first difference and a running sum that relate the step and the impulse in discrete time, and a derivative and a running integral that relate them in continuous time, should **not** be misinterpreted to mean that a first difference is a good "representation" of a derivative or that a running sum is a good "representation" of a running integral; rather, for this particular situation those operations play corresponding roles in the two domains.

As indicated above, there are a variety of mathematical difficulties with the continuous-time unit step and unit impulse that we do not attempt to address carefully in these lectures. The topic is treated formally through the use of what are referred to as generalized functions, a level of formalism well beyond what we require. The essential idea, discussed in Section 3.7 of the text, is that what matters about these functions — in particular the impulse — is not its value at each instant of time but how it behaves under integration.

This lecture also introduces systems. In their most general form, systems are hard to deal with analytically because they have no particular properties to exploit — general systems are simply too general. We define, discuss, and illustrate a number of system properties that we will find useful to refer to and exploit as the course proceeds: memory, invertibility, causality, stability, time invariance, and linearity. The last two become particularly significant from this point on. Somewhat amazingly, as we will see, simply knowing that a system is linear and time-invariant affords an incredibly powerful array of tools for analyzing and representing it. Not all systems have these properties, but many do, and those that do are often the easiest to understand and implement. Consequently, continuous-time and discrete-time systems that are linear and time-invariant become extremely significant in system design, implementation, and analysis in a broad array of applications.

## Discrete Time: Well-Defined Sequences

Start with the well-behaved side. The discrete-time unit impulse (unit sample) and unit step are ordinary sequences:

$$
\delta[n] = \begin{cases} 1, & n = 0 \\ 0, & n \neq 0 \end{cases}
\qquad
u[n] = \begin{cases} 1, & n \ge 0 \\ 0, & n < 0 \end{cases}
$$

Each converts into the other:

$$
\delta[n] = u[n] - u[n-1], \qquad u[n] = \sum_{k=-\infty}^{n} \delta[k]
$$

The first equation says the impulse is the **first difference** of the step; the second says the step is the **running sum** of the impulse. For example, $u[n] - u[n-5]$ is the "rectangular" sequence equal to 1 on $0 \le n \le 4$ and, expanded by the second equation, a sum of shifted impulses $u[n]-u[n-5] = \sum_{k=0}^{4}\delta[n-k]$. Writing signals as linear combinations of shifted impulses is exactly the starting point of the convolution representation in Lecture 4.

## Continuous Time: Discontinuity and Generalized Functions

The continuous-time unit step is discontinuous at $t = 0$:

$$
u(t) = \begin{cases} 1, & t > 0 \\ 0, & t < 0 \end{cases}
$$

(The value at $t = 0$ itself is immaterial; the text often takes $u(0) = 1/2$.) The unit impulse $\delta(t)$, by contrast, is not a function in the ordinary sense at all: infinite height, zero width, unit area. It is the idealized limit of a family of tall, narrow pulses with fixed area, and its rigorous treatment belongs to the theory of generalized functions. However mysterious the notation, its use is unambiguous:

$$
\int_{-\infty}^{\infty} \delta(t)\,dt = 1, \qquad \int_{-\infty}^{\infty} x(t)\,\delta(t-t_0)\,dt = x(t_0)
$$

The second equation is the **sifting property**: multiply by the impulse and integrate, and out comes the value of the signal at that point. The impulse–step relation parallels the discrete-time case:

$$
\delta(t) = \frac{du(t)}{dt}, \qquad u(t) = \int_{-\infty}^{t} \delta(\tau)\,d\tau
$$

That is what "what matters is not what it is, but what it does under integration" means concretely: the entire identity of $\delta(t)$ is defined by how it interacts with other functions inside an integral. Lecture 5 extends the same idea to behavior under convolution.

## Systems and Six Properties

A system is a rule mapping an input signal to an output signal, written $y = T\{x\}$. To ask "what kind of system is this?", use the following vocabulary:

- **Memory**: the output depends only on the current input → memoryless (e.g., $y(t) = 2x(t)$); otherwise the system has memory (e.g., $y[n] = \sum_{k=-\infty}^{n} x[k]$).
- **Invertibility**: distinct inputs give distinct outputs, and an inverse system recovers the input from the output (e.g., the inverse of $y[n] = x[n-1]$ is $y[n] = x[n+1]$; $y[n] = x^{2}[n]$ is not invertible).
- **Causality**: the output does not depend on future inputs; any system running in real time is causal.
- **Stability** (bounded-input bounded-output, BIBO): every bounded input produces a bounded output.
- **Time invariance**: shifting the input in time shifts the output by the same amount.
- **Linearity**: the superposition principle $T\{a x_1 + b x_2\} = a T\{x_1\} + b T\{x_2\}$.

These properties are independent of one another: a system can be linear but noncausal (the ideal delay $y(t) = x(t+1)$), or causal but nonlinear ($y(t) = x^{2}(t)$). From this point on, "is it LTI?" is the dividing line that organizes the course.

## Worked Examples: Judging Properties from Definitions

Take two systems for practice; every judgment goes back to a definition. First: $y(t) = (2 + \sin t)\,x(t)$. Memoryless ($y(t)$ looks only at the current $x(t)$); linear (a gain times the input preserves superposition); but **time-varying** — the gain $(2+\sin t)$ depends explicitly on time, so delaying the input by $T_0$ does not delay the output by $T_0$. Second: the accumulator $y[n] = \sum_{k=-\infty}^{n} x[k]$. Linear, time-invariant, causal, but **not stable** (the input $u[n]$ produces the unbounded ramp $y[n] = n+1$) and **not invertible** (summation throws away the starting point). Both examples are adapted from the official problem set; the practice section has matching multiple-choice questions.

## Summary

- $\delta[n]$ and $u[n]$ are ordinary sequences related by differencing and running sums; $\delta(t)$ and $u(t)$ require the generalized-function viewpoint: behavior, not point values.
- The sifting property $\int x(t)\delta(t-t_0)dt = x(t_0)$ is the identity card of the impulse.
- The six system properties (memory, invertibility, causality, stability, time invariance, linearity) are the judgment vocabulary of the course, and they are independent of one another.
- Linearity plus time invariance — LTI — is the gateway to the course's main storyline.
- Always argue from definitions, not from intuition.

Lecture 4 uses exactly these two properties, linearity and time invariance, to derive the central representation of LTI systems: convolution.
