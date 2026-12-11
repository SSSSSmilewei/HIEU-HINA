# Lecture 9: Fourier Transform Properties

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

The Fourier transform is a major cornerstone in the analysis and representation of signals and linear, time-invariant systems, and its elegance and importance cannot be overemphasized. Much of its usefulness stems directly from the properties of the Fourier transform, which we discuss for the continuous-time case in this lecture. Many of these properties might at first appear to be simple (or perhaps not so simple) mathematical manipulations of the analysis and synthesis equations. However, as we discuss issues such as filtering, modulation, and sampling in this and later lectures, it should become increasingly clear that each property has an important interpretation and meaning in the context of signals and signal processing.

## Conjugate Symmetry

The first property introduced in this lecture is the symmetry property, specifically the fact that for real-valued time functions the Fourier transform is conjugate symmetric:

$$
x(t)\ \text{real} \;\Rightarrow\; X(-j\omega) = X^{*}(j\omega)
$$

It follows that the real part and the magnitude of the Fourier transform of a real-valued time function are even functions of frequency, while the imaginary part and the phase are odd. Because of conjugate symmetry, in displaying or specifying the Fourier transform of a real-valued time function it is necessary to display the transform only for positive values of $\omega$.

## Scaling and Duality

A second important property is that of time and frequency scaling: a linear expansion (contraction) of the time axis has the effect in the frequency domain of a linear contraction (expansion); linear scaling in time is reflected in an inverse scaling in frequency.

$$
x(at) \leftrightarrow \frac{1}{|a|}\,X\!\left(\frac{j\omega}{a}\right)
$$

The shift in frequencies that occurs when we slow down or speed up a tape recording is a familiar illustration of this property. It is also one aspect of a broader set of trade-offs between the time and frequency domains: it is often desirable to design signals that are narrow in both time and frequency, and the scaling relationship indicates that these are competing requirements — making a signal narrower in time will typically broaden its Fourier transform.

Duality between the time and frequency domains is another important property, rooted in the fact that the analysis and synthesis equations look almost identical except for a factor of $1/2\pi$ and the difference of a minus sign in the exponential. Consequently, if we know the Fourier transform of a specified time function, then we also know the Fourier transform of a signal whose functional form is the same as the form of this Fourier transform; said another way, the Fourier transform of the Fourier transform is proportional to the original signal reversed in time:

$$
g(t) \leftrightarrow G(j\omega) \;\Rightarrow\; G(jt) \leftrightarrow 2\pi\,g(-j\omega)
$$

One consequence is that whenever we evaluate one transform pair we have another one for free. Another consequence is that an effective algorithm for computing the Fourier transform can, with only minor modification, compute the inverse transform as well — a fact heavily exploited in discrete-time signal analysis and processing.

## Time Shifting, Differentiation, Integration, and Parseval

The time-shifting property states that a linear displacement in time corresponds to a linear phase factor in the frequency domain:

$$
x(t - t_0) \leftrightarrow X(j\omega)\,e^{-j\omega t_0}
$$

The differentiation property is very useful, as we see in this lecture, for analyzing systems represented by linear constant-coefficient differential equations:

$$
\frac{dx(t)}{dt} \leftrightarrow j\omega\,X(j\omega)
$$

It also states that differentiating in the time domain emphasizes high frequencies: differentiation emphasizes abrupt changes, and the Fourier series discussion associated high frequencies with precisely such changes (the step discontinuity of the square wave) — the high frequencies are amplified relative to the low frequencies. The integration property is $\int_{-\infty}^{t} x(\tau)\,d\tau \leftrightarrow \frac{X(j\omega)}{j\omega} + \pi X(0)\,\delta(\omega)$; the linearity property is $a\,x_1(t) + b\,x_2(t) \leftrightarrow aX_1(j\omega) + bX_2(j\omega)$.

Parseval's relation ties the total energy in the time domain to the "spectral energy" in the frequency domain:

$$
\int_{-\infty}^{\infty} |x(t)|^2\,dt = \frac{1}{2\pi}\int_{-\infty}^{\infty} |X(j\omega)|^2\,d\omega
$$

## The Convolution Property and Filtering

Two major properties form the basis for a wide array of signal processing systems. The first is the convolution property: the Fourier transform maps convolution to multiplication — the Fourier transform of the convolution of two time functions is the product of their corresponding Fourier transforms.

$$
y(t) = h(t) * x(t) \;\Rightarrow\; Y(j\omega) = H(j\omega)\,X(j\omega)
$$

For the analysis of linear, time-invariant systems this is particularly useful, since the sometimes difficult problem of evaluating a convolution becomes a simple algebraic operation, namely multiplication. It also highlights the underlying fact: by decomposing a signal into a linear combination of complex exponentials — which is exactly what the Fourier transform does — the effect of an LTI system is simply to scale the (complex) amplitude of each exponential by a factor characteristic of the system, and this spectrum of scale factors is the Fourier transform of the system impulse response, the frequency response. This is the underlying basis for the concept of filtering. The ideal lowpass filter passes frequency components with $|\omega| \le \omega_c$ unchanged and removes the rest; the ideal differentiator $y(t) = dx(t)/dt$ corresponds to $H(j\omega) = j\omega$.

## The Modulation Property

The final property presented in this lecture is the modulation property, the dual of the convolution property: the Fourier transform of the product of two time functions is proportional to the convolution of their Fourier transforms.

$$
s(t)\,p(t) \leftrightarrow \frac{1}{2\pi}\big[S(j\omega) * P(j\omega)\big]
$$

This simple property provides the basis for the understanding and interpretation of amplitude modulation, which is widely used in communication systems; amplitude modulation in turn provides the basis for sampling — the major bridge between continuous-time and discrete-time signal processing and the foundation for many modern signal processing systems. In Lectures 10 and 11 we first develop the ideas of Fourier series and the Fourier transform for the discrete-time case so that we can then blend ideas for both classes of signals and systems.

## Summary

- For real signals the transform is conjugate symmetric: real part and magnitude even, imaginary part and phase odd; positive frequencies suffice.
- Time and frequency scale inversely: $x(at) \leftrightarrow \frac{1}{|a|}X(j\omega/a)$; narrow in time and narrow in frequency are competing requirements.
- Duality: the transform of the transform is proportional to the time-reversed original; a program for the forward transform computes the inverse with minor changes.
- Time shift gives a linear phase; differentiation multiplies by $j\omega$; integration divides by $j\omega$ and adds an area impulse; Parseval's relation connects time and frequency energy.
- Convolution ↔ multiplication ($Y = HX$) is the basis of filtering; product ↔ (1/2π) convolution is the basis of modulation and sampling.

Lecture 10 begins the discrete-time parallel theory: the discrete-time Fourier series.
