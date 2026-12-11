# Lecture 24: Butterworth Filters

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

To illustrate some of the ideas developed in Lecture 23, we introduce in this lecture a simple and particularly useful class of filters referred to as **Butterworth filters**. Filters in this class are specified by two parameters, the cutoff frequency and the filter order. The frequency response of these filters is monotonic, and the sharpness of the transition from the passband to the stopband is dictated by the filter order. For continuous-time Butterworth filters, the poles associated with the square of the magnitude of the frequency response are equally distributed in angle on a circle in the s-plane, concentric with the origin and having a radius equal to the cutoff frequency. When the cutoff frequency and the filter order have been specified, the poles characterizing the system function are readily obtained; once the poles are specified, it is straightforward to obtain the differential equation characterizing the filter.

In this lecture we illustrate the design of a discrete-time filter through the use of the impulse-invariant design procedure applied to a Butterworth filter. The filter specifications are given in terms of the discrete-time frequency variable and then mapped to a corresponding set of specifications for the continuous-time filter. A Butterworth filter meeting these specifications is determined, and the resulting continuous-time system function is then mapped to the desired discrete-time system function.

A limitation on the use of impulse invariance as a design procedure is the requirement that the continuous-time filter be bandlimited to avoid aliasing. An alternative procedure, called the bilinear transformation, corresponds to a mapping of the entire imaginary axis in the s-plane to once around the unit circle, and consequently there is no aliasing introduced. Since, however, the imaginary axis has infinite length and the unit circle has finite circumference, by necessity there must be a nonlinear distortion in the mapping between the two frequency axes. The use of the bilinear transformation is therefore limited to mapping filters that are approximately piecewise constant. For filters of this type, the inherent nonlinear distortion in the frequency axis is easily accommodated by prewarping the critical frequencies (e.g., passband edge and stopband edge) prior to carrying out the design of the associated continuous-time system. This procedure is illustrated with the design of a Butterworth filter.

## The Butterworth Frequency Response

For an Nth-order Butterworth lowpass filter the squared magnitude is

$$
|H(j\omega)|^{2} = \frac{1}{1+(\omega/\omega_{c})^{2N}}
$$

It decreases monotonically with no ripple whatsoever: it is maximally flat at $\omega = 0$ (the low-order derivatives all vanish there), and at high frequencies it rolls off at $20N$ dB per decade. At the cutoff frequency $\omega_{c}$ the magnitude is always $1/\sqrt{2}$ (−3 dB), independent of the order; the larger $N$ is, the sharper the transition from passband to stopband.

## Poles on the Butterworth Circle

The squared magnitude corresponds to $H(s)H(-s)$:

$$
H(s)H(-s) = \frac{1}{1+(s/j\omega_{c})^{2N}}
$$

Setting the denominator to zero yields $2N$ poles, equally distributed in angle on the circle of radius $\omega_{c}$ centered at the origin (the Butterworth circle):

$$
s_{k} = \omega_{c}\; e^{j\frac{(2k+1)\pi}{2N}}, \qquad k = 0, 1, \ldots, 2N-1
$$

To obtain a causal and stable $H(s)$, keep the $N$ poles in the left half-plane; the remaining $N$, symmetric about the imaginary axis, belong to $H(-s)$. Once the poles are fixed, the numerator of $H(s)$ is set by the condition $H(0) = 1$ (unity dc gain).

## Determining the Order and Cutoff from Specifications

Suppose the attenuation at the passband edge $\omega_{p}$ may be at most $K_{p}$ dB, while at least $K_{s}$ dB of attenuation is required at the stopband edge $\omega_{s}$. Substituting both points into the squared-magnitude expression and eliminating $\omega_{c}$ gives

$$
N \ \ge\ \frac{\lg\!\left[\dfrac{10^{K_{s}/10}-1}{10^{K_{p}/10}-1}\right]}{2\,\lg(\omega_{s}/\omega_{p})}
$$

Take the smallest integer $N$ not smaller than the right-hand side, then choose $\omega_{c}$: one may meet the stopband specification exactly (leaving margin in the passband), or vice versa. For example, with $\omega_{p} = 2\pi$ and $K_{p} = 1$ dB, $\omega_{s} = 3\pi$ and $K_{s} = 15$ dB, the bound gives $N \ge 5.88$, so $N = 6$.

## Designing a Digital Butterworth Filter with the Bilinear Transformation

Under the bilinear transformation the discrete-time and continuous-time frequencies correspond through $\Omega = \frac{2}{T}\tan\frac{\omega T}{2}$. The design flow: prewarp each critical frequency of the digital filter into a continuous-time frequency, determine $N$ and $\Omega_{c}$ from the continuous-time specifications to obtain the continuous-time Butterworth $H_{c}(s)$, then substitute $s = \frac{2}{T}\frac{1-z^{-1}}{1+z^{-1}}$ to obtain $H_{d}(z)$.

As a worked example, design a digital lowpass with at most 1 dB of attenuation at the passband edge $\omega_{p} = 0.2\pi$ and at least 15 dB at the stopband edge $\omega_{s} = 0.3\pi$, with $T = 1$. Prewarping gives $\Omega_{p} = 2\tan(0.1\pi) \approx 0.650$ and $\Omega_{s} = 2\tan(0.15\pi) \approx 1.019$; the order bound gives $N \ge 5.3$, so $N = 6$. Meeting the stopband specification exactly gives $\Omega_{c} = \Omega_{s}\big/(10^{1.5}-1)^{1/12} \approx 0.766$, which leaves about 0.4 dB of margin in the passband.

With impulse invariance, the bandlimited character of the continuous-time prototype must be checked first: the digital specifications are rescaled linearly ($\Omega = \omega/T$) into continuous-time ones, the prototype $H_{c}(s)$ is designed, and the poles are then mapped one by one; if the prototype's stopband rolloff is not fast enough, aliasing degrades the achieved stopband attenuation.

## Summary

- A Butterworth filter is specified by its cutoff frequency $\omega_{c}$ and order $N$; the magnitude response is monotonic and maximally flat at dc.
- The $2N$ poles of $H(s)H(-s)$ are equally distributed in angle on the Butterworth circle; the left-half-plane half belong to the causal, stable $H(s)$.
- The order is dictated by the stopband specification, computed by the formula and rounded up, after which $\omega_{c}$ is obtained by back-substitution.
- For digital designs, the bilinear transformation with prewarping avoids aliasing and suits piecewise-constant specifications; impulse invariance preserves shape but demands a bandlimited prototype.
