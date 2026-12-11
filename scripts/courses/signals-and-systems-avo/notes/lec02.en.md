# Lecture 2: Signals and Systems: Part I

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In this lecture we consider a number of basic signals that will be important building blocks later in the course: continuous-time and discrete-time sinusoidal signals, as well as real and complex exponentials.

Sinusoidal signals, in both continuous and discrete time, will become important building blocks for more general signals, and the representation using sinusoidal signals will lead to a very powerful set of ideas for representing signals and for analyzing an important class of systems. There are a number of distinctions between continuous-time and discrete-time sinusoids. Continuous-time sinusoids are **always periodic**; a time shift corresponds to a phase change and vice versa; and for the family of continuous-time sinusoids $A\cos\omega_0 t$, distinct values of $\omega_0$ give distinct signals. The situation is considerably different for discrete-time sinusoids: **not all** discrete-time sinusoids are periodic; while a time shift can be related to a change in phase, changing the phase cannot necessarily be associated with a simple time shift; and as the parameter $\Omega_0$ varies in the sequence $A\cos(\Omega_0 n + \phi)$, two sequences whose frequencies $\Omega_0$ differ by an integer multiple of $2\pi$ are in fact **indistinguishable**.

Another important class of signals is exponential signals. In continuous time, real exponentials are typically expressed in the form $Ce^{st}$; in discrete time, in the form $C\alpha^{n}$.

A third important class of signals discussed in this lecture is the continuous-time and discrete-time complex exponentials. In both cases the complex exponential can be expressed through Euler's relation as a real and an imaginary part, both sinusoidal with a phase difference of $\pi/2$ and with an envelope that is a real exponential. When the magnitude of the complex exponential is a constant, the real and imaginary parts neither grow nor decay with time — in other words, they are purely sinusoidal. In this case the continuous-time complex exponential is periodic; for discrete time, periodicity depends on whether the sinusoidal real and imaginary components are periodic.

In addition to the basic signals discussed in this lecture, a number of additional signals play important roles as building blocks; they are introduced in Lecture 3.

## Continuous-Time Sinusoids

The general form of a continuous-time sinusoid is

$$
x(t) = A\cos(\omega_0 t + \phi)
$$

with amplitude $A$, angular frequency $\omega_0$ (radians/second), and phase $\phi$. Frequency in hertz and period follow from $f = \omega_0/2\pi$ and $T = 1/f$:

$$
T = \frac{2\pi}{\omega_0}
$$

Shifting the time origin is equivalent to a phase change: $x(t - t_0) = A\cos\bigl(\omega_0 t + (\phi - \omega_0 t_0)\bigr)$. Since phase is defined only up to multiples of $2\pi$, time shifts and phase changes are interchangeable for continuous-time sinusoids.

Also, distinct positive values of $\omega_0$ give distinct signals: $\omega_0 = 0$ is a constant, and larger $\omega_0$ means faster oscillation — there is no pair of frequencies differing by $2\pi$ that produces the same signal. This is the first point of contrast with discrete time.

## Discrete-Time Sinusoids

The general form of a discrete-time sinusoid is

$$
x[n] = A\cos(\Omega_0 n + \phi)
$$

It differs from its continuous-time counterpart in three important ways. The central one is periodicity: $x[n + N] = x[n]$ requires $\Omega_0 N$ to be exactly an integer multiple of $2\pi$ — we need a positive integer $N$ and an integer $m$ satisfying

$$
\Omega_0 N = 2\pi m \quad \Longleftrightarrow \quad \frac{\Omega_0}{2\pi} = \frac{m}{N}
$$

The remaining distinctions and a corollary:

- **A phase change does not necessarily correspond to a time shift.** In continuous time "phase reduced by $\omega_0 t_0$" is exactly "shift by $t_0$"; in discrete time the shift must be an integer number of samples, and that freedom is gone.
- **Frequency is only meaningful over a $2\pi$ band.** $\Omega_0$ and $\Omega_0 + 2\pi k$ ($k$ integer) give exactly the same sequence, so only a $2\pi$-wide interval of $\Omega_0$ matters — by convention $-\pi < \Omega_0 \le \pi$; the fastest oscillation sits near $\Omega_0 = \pi$.
- **Larger frequency does not mean faster oscillation.** Combining the previous point: as $\Omega_0$ grows from 0 to $\pi$ the oscillation speeds up; from $\pi$ to $2\pi$ it slows back down.

A few worked examples of the criterion: for $\Omega_0 = \pi/2$, $\Omega_0/2\pi = 1/4$ and the period is $N = 4$; for $\Omega_0 = 3\pi/4$, $\Omega_0/2\pi = 3/8$ and $N = 8$; for $\Omega_0 = 1$ (radian), $\Omega_0/2\pi = 1/(2\pi)$ is irrational, no integers $m$, $N$ exist, and the sequence is not periodic. The practice section includes a numerical exercise on this.

## Real Exponentials

Real exponentials take the form

$$
x(t) = C e^{st}, \qquad x[n] = C\alpha^{n}
$$

In continuous time with real $s$, the sign of $s$ decides growth, decay, or constancy. In discrete time $|\alpha|$ sets the rate of growth or decay, and $\alpha < 0$ makes the sequence alternate in sign from sample to sample; for $-1 < \alpha < 0$ the result is an "alternating decay" that looks like no continuous-time real exponential.

## Complex Exponentials and Euler's Formula

Every complex-exponential representation rests on Euler's relation:

$$
e^{j\omega_0 t} = \cos\omega_0 t + j\sin\omega_0 t
$$

For the more general complex exponential $Ce^{st}$, substituting $s = \sigma + j\omega$ gives

$$
C e^{st} = C e^{\sigma t}\bigl(\cos\omega t + j\sin\omega t\bigr)
$$

The real and imaginary parts are a pair of sinusoids with envelope $e^{\sigma t}$ and a $\pi/2$ phase difference. When $\sigma = 0$ (constant magnitude) they are purely sinusoidal, and by Euler's formula any sinusoid can be reassembled from complex exponentials — the two languages translate into each other.

Periodicity mirrors the sinusoidal case: $e^{j\omega_0 t}$ has period $T = 2\pi/\omega_0$; the discrete-time $e^{j\Omega_0 n}$ is periodic if and only if $\Omega_0 N = 2\pi m$, again with the $2\pi$ effective band.

## Summary

- Continuous-time sinusoids are always periodic; time shift and phase are interchangeable; each $\omega_0$ gives a distinct signal.
- Discrete-time sinusoids may fail to be periodic; frequencies differing by integer multiples of $2\pi$ give identical sequences, so the effective band is only $2\pi$ wide.
- The periodicity condition $\Omega_0 N = 2\pi m$ forces $\Omega_0/2\pi$ to be rational, with period $N$ equal to the denominator in lowest terms.
- Real exponentials are governed by signs and magnitudes; complex exponentials decompose, via Euler's formula, into a real-exponential envelope times sinusoids.
- These signals are the "alphabet" of Fourier analysis — general signals will be built from them.

Lecture 3 adds the last two building blocks — the unit step and the unit impulse — and formally introduces systems and their properties.
