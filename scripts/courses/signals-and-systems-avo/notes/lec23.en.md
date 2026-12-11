# Lecture 23: Mapping Continuous-Time Filters to Discrete-Time Filters

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

In Lecture 22 we introduced the z-transform. In this lecture we discuss some of the properties of the z-transform and show how, as a result of these properties, the z-transform can be used to analyze systems described by linear constant-coefficient difference equations. The three most significant properties are the linearity property, the time-shifting property, and the convolution property. As a consequence of the convolution property, the z-transform of the output of an LTI system is the product of the z-transform of the input and the z-transform of the system impulse response, referred to as the system function. For any specific value $z = z_{0}$, $H(z_{0})$ corresponds to the change in (complex) gain of the eigenfunction $z_{0}^{n}$ as it passes through the system: $H(z)$ represents the spectrum of eigenvalues for discrete-time LTI systems, just as $H(s)$ represents the spectrum of eigenvalues for continuous-time LTI systems.

Based on the linearity, time-shifting, and convolution properties, applying the z-transform to a linear constant-coefficient difference equation converts it into an algebraic equation that can be solved for the system function. Closely paralleling the continuous-time discussion, this specifies the algebraic expression for the system function but does not explicitly specify the associated ROC. However, if in addition the system is specified to be causal, then the ROC must lie outside the circle bounded by the outermost pole; if the system is known to be stable, then the ROC of the system function must include the unit circle, extending inward and outward until it reaches a pole (or the origin and/or infinity). Typically (but not always) we assume causality when discussing systems described by difference equations. As with continuous time, first- and second-order discrete-time difference equations play a particularly important role as building blocks for higher-order systems.

In designing a discrete-time system, a variety of design procedures is available for obtaining a linear constant-coefficient difference equation to meet or approximate a given set of system specifications. One particularly important class of such procedures corresponds to mapping continuous-time designs to discrete-time designs. This approach is motivated in part by the fact that continuous-time filter design has a long and rich history: to the extent that well-developed design procedures for continuous-time systems can be exploited in the design of discrete-time systems, they should be. Furthermore, in many applications discrete-time systems are used to process continuous-time signals by exploiting the concepts of sampling; in such cases the discrete-time system to be designed and implemented is closely associated with a corresponding continuous-time system.

An often used but not highly desirable approach is to replace the derivatives in the differential equation describing the continuous-time system by simple forward or backward differences to obtain a discrete-time difference equation. The limitations of this approach are perhaps best understood by examining the corresponding mapping from the s-plane to the z-plane, from which it is evident that the frequency response can be severely distorted. In addition, with the use of forward differences, unstable discrete-time filters can result even when the continuous-time filter from which they are derived is stable.

A second approach is the impulse-invariant design procedure, whereby the discrete-time system function is determined so that the impulse response of the discrete-time system corresponds to samples of the impulse response of the continuous-time system. This procedure can equivalently be interpreted as a mapping of the poles of the system function. In terms of the corresponding frequency responses, the discrete-time frequency response is identical in shape to the continuous-time frequency response except for possible distortion due to aliasing. Consequently it is useful only for mapping continuous-time systems whose frequency response is bandlimited.

## Key Properties of the z-Transform

The three properties used over and over in this lecture are:

$$
x[n-n_{0}] \ \longleftrightarrow\ z^{-n_{0}} X(z)
$$

$$
x_{1}[n] * x_{2}[n] \ \longleftrightarrow\ X_{1}(z)\,X_{2}(z)
$$

The first follows from a change of variable in the defining sum, and the second is the convolution property, with an ROC at least the intersection of the two. Translating system properties into the z-domain:

- The system is stable if and only if the ROC of $H(z)$ includes the unit circle.
- The system is causal exactly when $h[n]$ is right-sided, in which case the ROC lies outside the outermost pole.
- The system is both causal and stable if and only if all poles lie inside the unit circle.

## Analyzing Systems Described by Difference Equations

For example, for the first-order system $y[n] + a\,y[n-1] = x[n]$, taking the z-transform of both sides gives

$$
H(z) = \frac{1}{1 + a z^{-1}}
$$

The pole is at $z = -a$. For the causal system the ROC is $|z| > |a|$, and the system is then stable if and only if $|a| < 1$, that is, the pole lies inside the unit circle. The same algebraic expression with a different ROC corresponds to a different (noncausal) system — the ROC remains indispensable.

## Mapping Method 1: Replacing Derivatives by Differences

Using the backward difference as an example, the first derivative is replaced by

$$
\frac{dy(t)}{dt} \ \longrightarrow\ \frac{y[n] - y[n-1]}{T}
$$

This corresponds to the mapping $s = \dfrac{1-z^{-1}}{T}$ (the forward difference corresponds to $s = \dfrac{z-1}{T}$). Examining this mapping from the s-plane to the z-plane exposes the limitations: the imaginary axis of the s-plane is no longer mapped to the unit circle, so the discrete-time frequency response is severely distorted relative to the continuous-time one; for the forward difference, left-half-plane poles can even map outside the unit circle, so a stable continuous-time filter can produce an unstable discrete-time filter.

## Mapping Method 2: Impulse Invariance

Suppose the continuous-time filter $H_{c}(s)$ has only first-order poles. The impulse-invariant method takes

$$
h[n] = T_{d}\; h_{c}(nT_{d})
$$

(Some texts and problem sets omit the factor $T_{d}$; the difference is a constant and does not affect pole locations or the response shape.) Under a partial-fraction expansion, each continuous-time pole maps according to

$$
s = s_{k} \ \longmapsto\ z = e^{s_{k}T_{d}}, \qquad e^{s_{k}t} \ \longrightarrow\ e^{s_{k}T_{d}n}
$$

In the frequency domain, the discrete-time frequency response is the superposition implied by sampling:

$$
H_{d}(e^{j\omega}) = \sum_{k=-\infty}^{\infty} H_{c}\!\left(j\,\frac{\omega - 2\pi k}{T_{d}}\right)
$$

If $H_{c}(j\Omega)$ is bandlimited to $\pi/T_{d}$, then within the principal interval $H_{d}(e^{j\omega}) = H_{c}(j\omega/T_{d})$ and the shape is exactly preserved (up to a linear rescaling of the frequency axis); otherwise the shifted replicas overlap and aliasing distorts the response. The method is therefore suitable only for filters that are essentially bandlimited, such as lowpass filters with sufficiently fast stopband rolloff.

## Mapping Method 3: The Bilinear Transformation

The bandlimited requirement of impulse invariance motivates a mapping that avoids aliasing altogether. The **bilinear transformation** takes

$$
s = \frac{2}{T}\,\frac{1-z^{-1}}{1+z^{-1}}
$$

It maps the entire imaginary axis of the s-plane one-to-one onto one full revolution of the unit circle in the z-plane, so no aliasing is introduced. The price is a nonlinear distortion between the two frequency axes: substituting $s = j\Omega$ and $z = e^{j\omega}$ gives

$$
\Omega = \frac{2}{T}\tan\frac{\omega T}{2}
$$

Since the imaginary axis has infinite length while the unit circle has finite circumference, the warping is unavoidable, and the bilinear transformation is therefore limited to mapping filters that are approximately **piecewise constant** (lowpass, highpass, bandpass, and the like).

For filters of this type the inherent nonlinear distortion in the frequency axis is easily accommodated by **prewarping** the critical frequencies (passband edge and stopband edge) using the relation above before carrying out the design of the continuous-time filter.

## Summary

- Linearity, time-shifting, and convolution turn a difference equation into an algebraic equation for the system function; the ROC is then fixed by causality and stability.
- Replacing derivatives by differences is simple but badly distorts the frequency response, and forward differences can map a stable continuous-time system into an unstable discrete-time one.
- Impulse invariance maps poles one by one, $s_{k} \mapsto e^{s_{k}T}$; with no aliasing the response shape is preserved, but the continuous-time filter must be bandlimited.
- The bilinear transformation $s = \frac{2}{T}\frac{1-z^{-1}}{1+z^{-1}}$ has no aliasing but warps the frequency axis; combined with prewarping it suits piecewise-constant filters.

Lecture 24 walks through the complete design flow for a Butterworth filter using both impulse invariance and the bilinear transformation.
