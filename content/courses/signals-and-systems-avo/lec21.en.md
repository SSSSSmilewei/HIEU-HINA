# Lecture 21: Continuous-Time Second-Order Systems

> This page is the original lecture notes from MIT OpenCourseWare RES.6-007, © MIT OpenCourseWare (Alan V. Oppenheim), CC BY-NC-SA 4.0, lightly edited and with supplementary sections added. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the markerboards and slides.

The properties of the Laplace transform make it particularly useful in analyzing LTI systems represented by linear constant-coefficient differential equations. Applying the Laplace transform to a differential equation converts it into an algebraic equation relating the Laplace transform of the system output to the product of the Laplace transform of the input and the Laplace transform of the system impulse response, referred to as the **system function**. The system function is readily obtained by inspection of the differential equation; the system impulse response is obtained by evaluating the inverse Laplace transform of the system function; and the response to any other input is evaluated by first multiplying the transform of the input by the system function and then applying the inverse Laplace transform.

## From Differential Equation to System Function

Two particularly important classes of systems described by linear constant-coefficient differential equations are first-order and second-order systems. In implementing higher-order systems it is very common to use first- and second-order systems as building blocks, and much of this lecture focuses on using the Laplace transform to describe the behavior of these building blocks. First-order systems are represented by a single pole in the $s$-plane, and second-order systems by a pair of poles; zeros may or may not be present, depending on whether the right-hand side of the differential equation contains derivative terms. Assuming the systems are causal, so that the impulse response is right-sided, the ROC of the system function is implicitly specified to be to the right of the rightmost pole.

For second-order systems, the poles lie either on the real axis or off it as a complex-conjugate pair, depending on the specific relationship between the coefficients. When both poles are real-valued the system is often referred to as **overdamped**; when they occur as a complex-conjugate pair the system is referred to as **underdamped**. In the time domain the underdamped case corresponds to an oscillatory impulse response with an exponential damping: the time constant of the damping is related to the real part of the pole locations, and the oscillatory behavior to the imaginary part. As the poles move closer to the $j\omega$-axis the damping decreases, and as the poles move parallel to the $j\omega$-axis the oscillatory behavior changes in frequency. Writing the second-order system in standard form,

$$
H(s)=\frac{\omega_n^2}{s^2+2\zeta\omega_n s+\omega_n^2},\qquad
s_{1,2}=-\zeta\omega_n\pm j\omega_n\sqrt{1-\zeta^2}
$$

the parameters read directly: $\omega_n$ is the undamped natural frequency and $\zeta$ the damping ratio. For $\zeta<1$ the poles form a complex-conjugate pair (underdamped); for $\zeta=1$ the two poles coincide at $-\omega_n$ (critically damped); for $\zeta>1$ they are two distinct real poles (overdamped). Engineering practice also uses the **quality factor** $Q$, and the overshoot $M_p$ of the underdamped unit-step response:

$$
Q=\frac{1}{2\zeta},\qquad
M_p=e^{-\pi\zeta/\sqrt{1-\zeta^2}}
$$

The larger the $Q$ (the smaller the $\zeta$), the longer the oscillation persists and the sharper the resonance peak; $M_p$ — the fraction by which the step response first exceeds its final value — depends on $\zeta$ alone.

## Reading the Frequency Response from the Pole-Zero Plot

Many of the properties of the frequency response can be inferred from inspection of the pole-zero pattern of the system function. Since the Laplace transform reduces to the Fourier transform for $s=j\omega$, the behavior of the system function on the $j\omega$-axis is the system frequency response. Evaluating geometrically — drawing vectors from the zeros and poles to points on the $j\omega$-axis — the frequency response of an underdamped second-order system typically exhibits a peak (a resonance) near $\omega_n$: as the poles move closer to the $j\omega$-axis the peak becomes increasingly sharp; the frequency location of this resonance is closely associated with the frequency of oscillation of the impulse response, and the width of the peak with the damping of the oscillations.

Since higher-order transfer functions can always be decomposed into a product or sum of first- and second-order transfer functions, these are important building blocks for more general systems. One illustration is speech synthesis: second-order underdamped systems are used to simulate the resonances of the vocal tract (the formants) in generating synthesized speech — demonstrated in this lecture by a vowel synthesizer; the Texas Instruments Speak & Spell realizes the same idea with discrete-time filters.

## Summary

- Differential equation → (Laplace transform) → algebraic equation; $H(s)$ follows by inspection, and for a causal system the ROC lies to the right of the rightmost pole.
- Standard second-order form $H(s)=\omega_n^2/(s^2+2\zeta\omega_n s+\omega_n^2)$: $\zeta<1$ underdamped (complex-conjugate poles, oscillation with decay), $\zeta>1$ overdamped (real poles), $\zeta=1$ critical.
- Pole real part → damping rate; imaginary part → oscillation frequency; $Q=1/2\zeta$; step-response overshoot $M_p=e^{-\pi\zeta/\sqrt{1-\zeta^2}}$.
- The frequency response follows geometrically from the pole-zero plot: the underdamped case resonates; poles near the $j\omega$-axis give a tall, narrow peak; peak location tracks the oscillation frequency, peak width tracks the damping.
- First- and second-order systems are the building blocks of higher-order systems; speech synthesis (formant simulation) is a classic application of underdamped second-order systems.

Lecture 22 carries the same ideas to discrete time by introducing the z-transform.
