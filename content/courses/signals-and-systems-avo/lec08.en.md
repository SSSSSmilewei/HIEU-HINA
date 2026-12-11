# Lecture 8: Continuous-Time Fourier Transform

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In this lecture we extend the Fourier series representation for continuous-time periodic signals to a representation of aperiodic signals. The basic approach is to construct a periodic signal from the aperiodic one by periodically replicating it, that is, by adding it to itself shifted by integer multiples of an assumed period $T_0$. As $T_0$ is increased indefinitely, the periodic signal then approaches, or represents in some sense, the aperiodic one; since the periodic signal can be represented through a Fourier series, this Fourier series representation as $T_0$ goes to infinity can be considered a representation as a linear combination of complex exponentials of the aperiodic signal. The resulting synthesis equation and the corresponding analysis equation are referred to as the inverse Fourier transform and the Fourier transform, respectively.

## Coefficients as Samples of an Envelope

In understanding how the Fourier series coefficients behave as the period of a periodic signal is increased, it is particularly useful to express the coefficients as samples of an envelope. The form of this envelope depends only on the shape of the signal over one period and not on the value of the period; the coefficients are then samples of this envelope spaced in frequency by the fundamental frequency. Consequently, as the period increases the envelope remains the same while the samples become increasingly dense; in the limit as the period approaches infinity the envelope itself represents the signal, and this envelope is defined as the Fourier transform of the aperiodic signal. Concretely, construct the periodic signal $\tilde{x}(t)$ with $\tilde{x}(t) = x(t)$ for $|t| \le T_0/2$, periodically replicated beyond; its series coefficients are

$$
a_k = \frac{1}{T_0}\int_{-T_0/2}^{T_0/2} x(t)\,e^{-jk\omega_0 t}\,dt, \qquad \omega_0 = \frac{2\pi}{T_0}
$$

Define the envelope, i.e. the Fourier transform,

$$
X(j\omega) = \int_{-\infty}^{\infty} x(t)\,e^{-j\omega t}\,dt
$$

then $T_0\,a_k = X(j\omega)\big|_{\omega = k\omega_0}$: the coefficients (times $T_0$) are exactly the samples of the envelope at $\omega = k\omega_0$.

## The Fourier Transform Pair

Letting $T_0 \to \infty$: $\omega_0 \to 0$, the samples become infinitely dense, the summation passes to an integral, $\tilde{x}(t) \to x(t)$, and the synthesis equation becomes

$$
x(t) = \frac{1}{2\pi}\int_{-\infty}^{\infty} X(j\omega)\,e^{j\omega t}\,d\omega
$$

Together with the analysis equation

$$
X(j\omega) = \int_{-\infty}^{\infty} x(t)\,e^{-j\omega t}\,dt
$$

these form a Fourier transform pair, written $x(t) \leftrightarrow X(j\omega)$. Although developed starting from the Fourier series, the Fourier transform in fact becomes a framework that encompasses both aperiodic and periodic signals.

## Two Examples

Example one: the single-sided exponential $x(t) = e^{-at}u(t)$ with $a$ real and positive.

$$
X(j\omega) = \int_{0}^{\infty} e^{-at}\,e^{-j\omega t}\,dt = \frac{1}{a + j\omega}
$$

Its magnitude $|X(j\omega)| = 1/\sqrt{a^2 + \omega^2}$ is an even function of frequency, and its phase $-\arctan(\omega/a)$ is odd. Plotting the logarithmic magnitude $20\log_{10}|X(j\omega)|$ in decibels versus frequency yields the Bode plot commonly used in engineering.

Example two: a rectangular pulse of unit height, centered at the origin, with total width $T_1$.

$$
X(j\omega) = \int_{-T_1/2}^{T_1/2} e^{-j\omega t}\,dt = \frac{2\sin(\omega T_1/2)}{\omega}
$$

This is a sinc-type function: $X(0) = T_1$ (the area of the pulse) at $\omega = 0$, with zeros at $\omega = 2\pi m/T_1$ for nonzero integers $m$.

## The Fourier Transform of a Periodic Signal

For a periodic signal we can define its Fourier transform as an impulse train: impulses occur at integer multiples of the fundamental frequency, with areas equal to $2\pi$ times the corresponding Fourier series coefficients.

$$
X(j\omega) = 2\pi\sum_{k=-\infty}^{\infty} a_k\,\delta(\omega - k\omega_0)
$$

Substituting this into the synthesis equation, the integral picks out the corresponding term at each impulse, and the inverse transform reduces to the Fourier series synthesis equation, so the definition is self-consistent. The simplest special case is a single complex exponential: $e^{j\omega_0 t} \leftrightarrow 2\pi\delta(\omega - \omega_0)$.

## Three Relations Between Series and Transform

Let $\tilde{x}(t)$ have period $T_0$ and series coefficients $a_k$, and let $x(t)$ denote one of its periods. Several relationships between the Fourier series and the Fourier transform are important to recognize. First, the Fourier transform of a periodic signal is an impulse train with impulse areas proportional to the series coefficients (differing by the factor $2\pi$). Second, the Fourier series coefficients of a periodic signal equal the samples of the Fourier transform of one period, scaled by $1/T_0$:

$$
a_k = \frac{1}{T_0}\,X(j\omega)\Big|_{\omega = k\omega_0}
$$

that is, the Fourier transform of one period is the envelope of these samples. Third, as $T_0 \to \infty$ the Fourier series of the periodic signal approaches the Fourier transform of the aperiodic signal represented by a single period.

## Summary

- Periodically replicate an aperiodic signal and let the period go to infinity; the limit of its Fourier series is the Fourier transform, and the coefficients (times $T_0$) are samples of the envelope.
- The transform pair: $X(j\omega) = \int_{-\infty}^{\infty} x(t)e^{-j\omega t}dt$, $x(t) = \frac{1}{2\pi}\int_{-\infty}^{\infty} X(j\omega)e^{j\omega t}d\omega$.
- $e^{-at}u(t) \leftrightarrow \frac{1}{a+j\omega}$; a rectangular pulse $\leftrightarrow$ a sinc-type function whose value at $\omega = 0$ equals the pulse area.
- The Fourier transform of a periodic signal is the impulse train $X(j\omega) = 2\pi\sum_k a_k\,\delta(\omega - k\omega_0)$.
- Series coefficients equal samples of the one-period transform divided by $T_0$; as the period goes to infinity the series passes into the transform.

Lecture 9 continues with the important properties of the continuous-time Fourier transform.
