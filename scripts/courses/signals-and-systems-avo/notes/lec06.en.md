# Lecture 6: Systems Represented by Differential and Difference Equations

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

An important class of linear, time-invariant systems consists of systems represented by linear constant-coefficient differential equations in continuous time and linear constant-coefficient difference equations in discrete time. Continuous-time LTI systems that satisfy differential equations are very common: they include electrical circuits composed of resistors, inductors, and capacitors, and mechanical systems composed of masses, springs, and dashpots. In discrete time, a wide variety of data filtering, time series analysis, and digital filtering systems and algorithms are described by difference equations.

In this lecture we review the time-domain solution for linear constant-coefficient differential equations and show how the same basic strategy applies to difference equations. The review is presented somewhat quickly, assuming you have had some prior exposure to differential equations and their time-domain solution, perhaps in the context of circuits or mechanical systems. In any case, in Lecture 9, after we have developed the Fourier transform, we will see some more efficient (at least mathematically) ways of obtaining the solution.

In considering the time-domain solution to linear constant-coefficient differential and difference equations, we should recognize a number of important features. Foremost is the fact that the differential or difference equation by itself specifies a family of responses only for a given input $x(t)$. In particular, we can always add to any solution another solution that satisfies the homogeneous equation corresponding to $x(t)$ or $x[n]$ being zero. Thus, for unique specification of a system, some auxiliary conditions (for example, a set of initial conditions) are needed in addition to the equation, to specify the arbitrary constants present in the homogeneous solution.

In Lecture 5 we showed that a linear, time-invariant system has the property that if the input is zero for all time, then the output will also be zero for all time. Consequently, a linear, time-invariant system specified by a linear constant-coefficient differential or difference equation must have its auxiliary conditions consistent with that property. If the system is causal in addition to being linear and time-invariant, then the auxiliary conditions correspond to the requirement of **initial rest**: if the input is zero prior to some time, then the output must be zero at least until the same time. In the context of RLC circuits, for example, this corresponds to an assumption of no initial capacitor voltages or inductor currents prior to the time at which the input becomes nonzero.

An important distinction between the continuous-time and discrete-time cases is that for causal systems the difference equation can be reformulated as an explicit relationship stating how successive values of the output can be computed from previously computed output values and the input. This recursive procedure for calculating the response of a difference equation is extremely useful in implementing causal systems. However, it is important to recognize that either in algebraic terms or in terms of block diagrams, a difference equation can often be rearranged into other forms leading to implementations with particular advantages. As illustrated in the lecture, the most direct representation of a difference equation in a block diagram or algorithm is often not the most efficient. Since the order in which LTI systems are cascaded does not affect the overall input–output response, the most direct representation can be rearranged so that its implementation requires significantly less memory, or equivalently delay registers. Many other rearrangements exist as well. Similar kinds of rearrangements of block diagrams also apply to the realizations of linear constant-coefficient differential equations for continuous-time systems.

## General Form

An $N$-th order linear constant-coefficient differential equation is written

$$
\sum_{k=0}^{N} a_k \frac{d^{k} y(t)}{dt^{k}} = \sum_{k=0}^{M} b_k \frac{d^{k} x(t)}{dt^{k}}
$$

The coefficients must be constants, and together with initial-rest auxiliary conditions the equation defines a causal LTI system. The discrete-time counterpart is the $N$-th order linear constant-coefficient difference equation:

$$
\sum_{k=0}^{N} a_k\, y[n-k] = \sum_{k=0}^{M} b_k\, x[n-k]
$$

The two equations look almost identical — the parallel development again: the solution strategy, the structure of the solution, and the block-diagram realizations all carry over, with derivatives replaced by shifts.

## Homogeneous and Particular Solutions

The time-domain method splits the total solution into two parts: a **homogeneous solution** (the natural response, dictated by the equation itself) plus a **particular solution** (the forced response, dictated by the input). The homogeneous solution comes from the characteristic equation. Take the equation from the official problem set:

$$
\frac{d^{2}y(t)}{dt^{2}} + 3\,\frac{dy(t)}{dt} + 2\,y(t) = 0
$$

Substituting the trial solution $y(t) = e^{st}$ yields the characteristic equation

$$
s^2 + 3s + 2 = (s+1)(s+2) = 0
$$

with roots $s = -1$ and $s = -2$, so the homogeneous solution is

$$
y_h(t) = K_1 e^{-t} + K_2 e^{-2t}
$$

The particular solution is chosen to match the input: try an exponential of the same form for an exponential input and solve for the coefficient; polynomials for polynomials, same-frequency sinusoids for sinusoids. Total = homogeneous + particular, then use the auxiliary conditions to fix $K_1$, $K_2$.

## Auxiliary Conditions and Initial Rest

The same equation with different auxiliary conditions describes different systems — strictly speaking, only with **initial rest** do we get a linear, time-invariant (and causal) system. Formally:

$$
x(t) = 0 \ \ (t < t_0) \ \Longrightarrow\ y(t) = 0 \ \ (t < t_0)
$$

Note this is not a blanket "all initial conditions are zero" statement independent of the input; it is relative to the time the input is applied: the system "wakes up" when the input arrives. The RLC analogy: before the source is connected, the capacitors hold no voltage and the inductors no current.

## Recursive Solution of a Difference Equation

Take the first-order example from the official problem set:

$$
y[n] + \tfrac{1}{2}\,y[n-1] = x[n]
$$

Initial rest plus causality turns it into the explicit recursion

$$
y[n] = x[n] - \tfrac{1}{2}\,y[n-1]
$$

With input $\delta[n]$, compute point by point: $y[0] = 1$, $y[1] = -\tfrac{1}{2}$, $y[2] = \tfrac{1}{4}$, …; by induction the unit impulse response is $h[n] = \bigl(-\tfrac{1}{2}\bigr)^{n} u[n]$. The recursion is the plainest program implementation of a digital filter; the practice section has you verify it point by point.

## Block Diagrams and Structural Rearrangements

The most direct realization of a difference equation is **direct form I**: the nonrecursive and recursive sections in cascade. Using the commutativity of LTI cascade, swap the two sections and share the intermediate variable; the delay elements drop from $N + M$ to $\max(N, M)$, giving **direct form II**. Cascade and parallel forms offer further choices, each with advantages in numerical precision, coefficient quantization, or storage. The continuous-time case is fully parallel, with integrators in place of delay elements. The various realizations of one equation are "same input–output, different inside" — exactly where the cascade-order theorem of Lecture 5 earns its keep.

## Summary

- A linear constant-coefficient differential/difference equation plus initial rest defines a causal LTI system — the most common concrete carrier of LTI theory.
- The equation specifies only a family of solutions; auxiliary conditions fix the homogeneous constants, and initial rest is the standard choice consistent with "zero input ⇒ zero output".
- The solution = homogeneous part (characteristic equation) + particular part (matched to the input).
- A difference equation can be written as a recursion — the direct algorithm behind digital filter implementations.
- Direct forms I/II and related rearrangements exploit cascade-order invariance to save delay elements; continuous time swaps delays for integrators.

Lecture 7 begins the continuous-time Fourier series — the first step from the time domain into the frequency domain.
